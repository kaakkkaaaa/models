"""Train and evaluate one SetFit text classifier on an Indonesian benchmark task.

Tasks (native Indonesian data, downloaded from the benchmarks' GitHub repos at pinned commits):
  smsa     IndoNLU SmSA: document sentiment, 3 classes (positive, negative, neutral); 11,000 / 1,260 / 500
  emot     IndoNLU EmoT: tweet emotion, 5 classes (anger, fear, happy, love, sadness); 3,521 / 440 / 440
  indolem  IndoLEM sentiment: tweets and hotel reviews, 2 classes (0 negative, 1 positive), 5 folds of
           3,638-3,645 / 399 / 1,004-1,011

Two training settings, picked by --shots:
  8, 64    the SetFit paper's few-shot setup (huggingface/setfit scripts/setfit/run_fewshot.py): N examples per
           class drawn with the run's seed, num_iterations=20 pairs per example, 1 epoch, batch 16,
           max length 256, body learning rate 2e-5, logistic regression head.
  500      the setup of firqaaa/indo-setfit-bert-base-p1/p2/p3 (from their model cards): 500 examples per class,
           oversampling (every pair), 1 epoch, batch 128, max length 512, body learning rate 2e-5,
           logistic regression head.
Any other --shots value uses the few-shot setup. The settings can be overridden with the flags below.

Scores are computed on the dev and test splits after training. Nothing is tuned on the test split.
  f1_paper   the F1 each benchmark's paper reports: macro F1 for IndoNLU (utils/metrics.py), binary F1 of
             the positive class for IndoLEM (sentiment/bert.py, averaged over the 5 folds by summarize.py)
  macro_f1, accuracy   for every task

For IndoLEM, the fold is --fold, or seed % 5 when not given, so seeds 0-9 cover each fold twice.

The script writes OUT/result.json, and with --save the trained model to OUT/model. It never pushes to the Hub.

Setup (Python 3.13; tested on 2026-12-06):
    pip install "setfit==1.2.0"
which installed sentence-transformers 6.3.0, transformers 5.26.0, torch 2.15.0, datasets 5.2.0, scikit-learn 1.9.1.

Usage:
    python train_setfit.py --task smsa --shots 8 --seed 0 --out runs/sbert/smsa/8-shot/seed0
    python train_setfit.py --task emot --shots 500 --base indobenchmark/indobert-base-p1 --save --out runs/indobert/emot/500-shot/seed42
"""
import argparse
import csv
import io
import json
import os
import time
import urllib.request

import numpy as np
from datasets import Dataset
from setfit import SetFitModel, Trainer, TrainingArguments, sample_dataset
from sklearn.metrics import accuracy_score, f1_score

INDONLU = "https://raw.githubusercontent.com/IndoNLP/indonlu/ce728f6926a36174b9923dfe49d6a6839b6e9bb7/dataset"
INDOLEM = "https://raw.githubusercontent.com/indolem/indolem/777fdc680cfa85243f08e60045e3d34ca49756ed/sentiment/data"
SIZES = {  # rows per split, from the IndoNLU paper (Table 1)
    "smsa": {"train": 11000, "dev": 1260, "test": 500},
    "emot": {"train": 3521, "dev": 440, "test": 440},  # the paper says 442; the released file has 440
}
FEWSHOT = dict(batch=16, epochs=1, num_iterations=20, max_length=256)
P_MODELS = dict(batch=128, epochs=1, num_iterations=None, max_length=512)


def fetch(url):
    with urllib.request.urlopen(url) as r:
        return r.read().decode("utf-8")


def load_task(task, fold):
    """Return {"train", "dev", "test"} lists of (text, label) with string labels."""
    splits = {}
    if task == "smsa":
        # TSV without a header: text <tab> label. Texts contain quote characters, so no quoting.
        for name, file in [("train", "train_preprocess"), ("dev", "valid_preprocess"), ("test", "test_preprocess")]:
            rows = csv.reader(io.StringIO(fetch(f"{INDONLU}/smsa_doc-sentiment-prosa/{file}.tsv")),
                              delimiter="\t", quoting=csv.QUOTE_NONE)
            splits[name] = [(r[0], r[1]) for r in rows if r]
    elif task == "emot":
        # CSV with a header: label,tweet
        for name, file in [("train", "train_preprocess"), ("dev", "valid_preprocess"), ("test", "test_preprocess")]:
            rows = list(csv.reader(io.StringIO(fetch(f"{INDONLU}/emot_emotion-twitter/{file}.csv"))))
            assert rows[0] == ["label", "tweet"], rows[0]
            splits[name] = [(r[1], r[0]) for r in rows[1:]]
    elif task == "indolem":
        # CSV with a header: sentence,sentiment; 0 = negative, 1 = positive
        names = {"0": "negative", "1": "positive"}
        for name in ["train", "dev", "test"]:
            rows = list(csv.reader(io.StringIO(fetch(f"{INDOLEM}/{name}{fold}.csv"))))
            assert rows[0] == ["sentence", "sentiment"], rows[0]
            splits[name] = [(r[0], names[r[1]]) for r in rows[1:]]
    else:
        raise ValueError(task)
    if task in SIZES:
        for name, n in SIZES[task].items():
            assert len(splits[name]) == n, f"{task} {name}: {len(splits[name])} rows, expected {n}"
    return splits


def to_dataset(rows):
    return Dataset.from_dict({"text": [t for t, _ in rows], "label": [y for _, y in rows]})


def scores(task, gold, pred):
    out = {
        "accuracy": accuracy_score(gold, pred),
        "macro_f1": f1_score(gold, pred, average="macro"),
    }
    out["f1_paper"] = f1_score(gold, pred, pos_label="positive") if task == "indolem" else out["macro_f1"]
    return {k: round(float(v), 4) for k, v in out.items()}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--task", choices=["smsa", "emot", "indolem"], required=True)
    ap.add_argument("--shots", type=int, required=True, help="examples per class: 8, 64 (paper) or 500 (p-models)")
    ap.add_argument("--seed", type=int, default=0, help="draws the examples and seeds training")
    ap.add_argument("--fold", type=int, default=None, help="IndoLEM fold 0-4; default seed %% 5")
    ap.add_argument("--base", default="firqaaa/indo-sentence-bert-base")
    ap.add_argument("--batch", type=int, default=None)
    ap.add_argument("--epochs", type=int, default=None)
    ap.add_argument("--num-iterations", type=int, default=None, help="pairs per example; 0 = oversampling")
    ap.add_argument("--max-length", type=int, default=None)
    ap.add_argument("--lr", type=float, default=2e-5, help="body learning rate")
    ap.add_argument("--amp", action="store_true", help="mixed precision (off in the paper and the p-models)")
    ap.add_argument("--save", action="store_true", help="also save the trained model to OUT/model")
    ap.add_argument("--out", required=True)
    a = ap.parse_args()

    preset = P_MODELS if a.shots >= 500 else FEWSHOT
    batch = a.batch or preset["batch"]
    epochs = a.epochs or preset["epochs"]
    num_iterations = preset["num_iterations"] if a.num_iterations is None else (a.num_iterations or None)
    max_length = a.max_length or preset["max_length"]
    fold = (a.fold if a.fold is not None else a.seed % 5) if a.task == "indolem" else None

    splits = load_task(a.task, fold)
    full_train = to_dataset(splits["train"])
    labels = sorted(set(full_train["label"]))
    train = sample_dataset(full_train, label_column="label", num_samples=a.shots, seed=a.seed)
    counts = {y: train["label"].count(y) for y in labels}
    print(f"{a.task}{'' if fold is None else f' fold {fold}'}: train {len(train)} of {len(full_train)} {counts}, "
          f"dev {len(splits['dev'])}, test {len(splits['test'])}", flush=True)

    model = SetFitModel.from_pretrained(a.base, labels=labels)
    model.model_body.max_seq_length = max_length

    args = TrainingArguments(
        output_dir=os.path.join(a.out, "checkpoints"),
        batch_size=batch,
        num_epochs=epochs,
        num_iterations=num_iterations,  # None: sampling_strategy="oversampling"
        sampling_strategy="oversampling",
        body_learning_rate=a.lr,
        use_amp=a.amp,
        seed=a.seed,
        save_strategy="no",
        report_to="none",
    )
    trainer = Trainer(model=model, args=args, train_dataset=train)
    t0 = time.time()
    trainer.train()
    minutes = (time.time() - t0) / 60

    result = {
        "task": a.task, "fold": fold, "shots": a.shots, "seed": a.seed, "base": a.base,
        "train_rows": len(train), "train_counts": counts,
        "settings": {"batch": batch, "epochs": epochs, "num_iterations": num_iterations,
                     "sampling": "oversampling" if num_iterations is None else f"{num_iterations} pairs per example",
                     "max_length": max_length, "body_lr": a.lr, "amp": a.amp},
        "train_minutes": round(minutes, 2),
    }
    for name in ["dev", "test"]:
        texts = [t for t, _ in splits[name]]
        gold = [y for _, y in splits[name]]
        pred = np.asarray(model.predict(texts, batch_size=64, use_labels=True)).tolist()
        result[name] = scores(a.task, gold, pred)
    print(json.dumps(result, indent=2), flush=True)

    os.makedirs(a.out, exist_ok=True)
    with open(os.path.join(a.out, "result.json"), "w") as f:
        json.dump(result, f, indent=2)
    if a.save:
        model.save_pretrained(os.path.join(a.out, "model"))


if __name__ == "__main__":
    main()

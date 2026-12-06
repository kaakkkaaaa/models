"""Train a SetFit ABSA model (aspect + polarity) on the Indonesian SemEval-2014 datasets.

Follows the SetFit ABSA guide (https://huggingface.co/docs/setfit/how_to/absa) and the hyperparameters
of the English reference model tomaarsen/setfit-absa-bge-small-en-v1.5-restaurants-{aspect,polarity}:
batch 256, 5 epochs, body LR (2e-5, 1e-5), head LR 0.01, oversampling, CosineSimilarityLoss, seed 42,
evaluation every 50 steps with early stopping (patience 5) on the best checkpoint.

--mode fewshot  the guide's split: train = train[0:128], eval = train[128:256]
--mode full     the whole train split minus a 10% development set of sentences (seed 42) used for
                early stopping; num_iterations=10 pairs per sample and 1 epoch instead of all
                oversampled pairs (millions at this size), and evaluation capped at 50 steps,
                to keep a full run at about 1.5 h on a T4. Full runs use --batch 64: at 128 the longer
                sentences of the full data run out of memory on a 16 GB T4 (few-shot runs use 128).

Both modes are then scored on the full test split (official SemEval-2014 gold labels), which is never
used for training or model selection.

Usage: python train_absa.py --domain restaurants --mode fewshot --out DIR
"""

import argparse
import json
import os
import random
import time

from datasets import load_dataset
from setfit import AbsaModel, AbsaTrainer, SetFitModelCardData, TrainingArguments
from transformers import EarlyStoppingCallback

ap = argparse.ArgumentParser()
ap.add_argument("--domain", choices=["restaurants", "laptops"], required=True)
ap.add_argument("--mode", choices=["fewshot", "full"], required=True)
ap.add_argument("--base", default="firqaaa/indo-sentence-bert-base")
ap.add_argument("--spacy", default="id_core_web_lg")
ap.add_argument("--batch", type=int, default=256)
ap.add_argument("--seed", type=int, default=42)
ap.add_argument("--repo-prefix", default="firqaaa/setfit-absa-indo-sentence-bert-base")
ap.add_argument("--out", required=True)
a = ap.parse_args()

dataset_id = f"firqaaa/setfit-absa-semeval-{a.domain}-id"
cols = ["text", "span", "label", "ordinal"]
ds = load_dataset(dataset_id)
full_train = ds["train"].select_columns(cols)
test = ds["test"].select_columns(cols)

if a.mode == "fewshot":
    train = full_train.select(range(128))
    dev = full_train.select(range(128, 256))
else:
    texts = sorted(set(full_train["text"]))
    random.Random(a.seed).shuffle(texts)
    dev_texts = set(texts[: len(texts) // 10])
    train = full_train.filter(lambda r: r["text"] not in dev_texts)
    dev = full_train.filter(lambda r: r["text"] in dev_texts)
print(f"train rows {len(train)}, dev rows {len(dev)}, test rows {len(test)}", flush=True)

suffix = f"{a.domain}" + ("-fewshot" if a.mode == "fewshot" else "")
repo = f"{a.repo_prefix}-{suffix}"
card = SetFitModelCardData(
    language="id",
    license="cc-by-nc-sa-4.0",
    dataset_id=dataset_id,
    dataset_name=f"SemEval 2014 Task 4 ({a.domain.capitalize()}), Indonesian machine translation",
    model_id=repo,
)
model = AbsaModel.from_pretrained(a.base, spacy_model=a.spacy, model_card_data=card)

common = dict(
    output_dir=os.path.join(a.out, "checkpoints"),
    batch_size=(a.batch, a.batch),
    body_learning_rate=(2e-5, 1e-5),
    head_learning_rate=0.01,
    sampling_strategy="oversampling",
    warmup_proportion=0.1,
    seed=a.seed,
    use_amp=True,
    eval_strategy="steps",
    save_strategy="steps",
    load_best_model_at_end=True,
    save_total_limit=2,
    report_to="none",
)
if a.mode == "fewshot":
    args = TrainingArguments(num_epochs=(5, 5), eval_steps=50, save_steps=50, **common)
else:
    steps = 100 * 128 // a.batch  # evaluate after the same number of pairs at any batch size
    args = TrainingArguments(num_epochs=(1, 1), num_iterations=10, eval_steps=steps, save_steps=steps,
                             eval_max_steps=50, **common)

trainer = AbsaTrainer(model, args=args, train_dataset=train, eval_dataset=dev,
                      callbacks=[EarlyStoppingCallback(early_stopping_patience=5)])
t0 = time.time()
trainer.train()
train_min = (time.time() - t0) / 60

dev_metrics = trainer.evaluate(dev)
test_metrics = trainer.evaluate(test)  # last, so the model card reports the test split
result = {"domain": a.domain, "mode": a.mode, "base": a.base, "spacy": a.spacy, "batch": a.batch,
          "train_rows": len(train), "dev_rows": len(dev), "test_rows": len(test),
          "dev": dev_metrics, "test": test_metrics, "train_minutes": round(train_min, 1), "repo": repo}
print(json.dumps(result, indent=2), flush=True)
model.save_pretrained(os.path.join(a.out, f"{repo.split('/')[1]}-aspect"),
                      os.path.join(a.out, f"{repo.split('/')[1]}-polarity"))
json.dump(result, open(os.path.join(a.out, "result.json"), "w"), indent=2)

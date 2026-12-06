"""Train an Indonesian Sentence-BERT model like firqaaa/indo-sentence-bert-base.

RECONSTRUCTION. The script that trained the published model (September 2022, sentence-transformers 2.2.2,
transformers 4.20.1, torch 1.11.0) was not kept. This one was rebuilt on 2026-12-06 from the model's config files
and the training section that sentence-transformers wrote into its model card. It uses the current
SentenceTransformerTrainer API with the same settings as the old model.fit() call:

  known from the model / model card                 unknown or assumed
  ----------------------------------------------    ----------------------------------------------------------
  base model indobenchmark/indobert-base-p1         the training data (not named in the card; see below)
  Transformer(max_seq_length=512) + mean pooling    seed
  MultipleNegativesRankingLoss(scale=20, cos_sim)   AMP (off here: fit() defaults to use_amp=False)
  NoDuplicatesDataLoader, batch size 16
  19,644 batches per epoch (~314k training examples)
  5 epochs, AdamW, lr 2e-5, weight decay 0.01,
  WarmupLinear schedule, 9,930 warmup steps,
  max_grad_norm 1, no evaluator

Data. MNRL with NoDuplicatesDataLoader is the setup from the SBERT example training_nli_v2.py, which builds
(anchor, positive, hard negative) triplets from NLI data. The card does not say which dataset was used, so the
script takes either:
  --format nli       an NLI dataset with premise / hypothesis / label columns. Triplets are built as in
                     training_nli_v2.py: each pair is recorded in both directions, and every sentence with an
                     entailment and a contradiction partner gives (sentence, entailment, contradiction) and
                     (entailment, sentence, contradiction), with the partners picked at random.
  --format pairs     a dataset whose columns are already (anchor, positive) or (anchor, positive, negative);
                     the first two or three columns are used, in order.
The script prints the number of batches per epoch next to the card's 19,644, as a check on the data.

Warmup. training_nli_v2.py sets warmup to 10% of all steps, which would be 9,822 for 19,644 x 5; the card says
9,930. The default here is the card's value; pass --warmup-ratio 0.1 to use the example's rule instead.

This script only writes to --out. It never pushes to the Hugging Face Hub.

Setup (Python 3.13; tested for a few steps on 2026-12-06 with these versions):
    pip install "sentence-transformers==6.3.0" "transformers==5.26.0" "torch==2.15.0" "datasets==5.2.0" accelerate

Usage:
    # NLI data (label ids: 0 entailment, 2 contradiction, as in SNLI / MNLI / IndoNLI)
    python train_sbert.py --data nli_train.jsonl --format nli --out runs/indo-sbert-base
    # string labels
    python train_sbert.py --data nli_train.csv --format nli --entailment-label Berhubungan \
        --contradiction-label Kontradiktif --out runs/indo-sbert-base
    # local triplets (CSV / TSV / JSON / JSONL / Parquet)
    python train_sbert.py --data triplets.jsonl --format pairs --out runs/indo-sbert-base
    # smoke test
    python train_sbert.py --data nli_train.jsonl --format nli --out runs/smoke --epochs 1 --max-samples 64
"""
import argparse
import math
import os
import random
from collections import defaultdict

from datasets import Dataset, load_dataset
from sentence_transformers import SentenceTransformer, SentenceTransformerTrainer, SentenceTransformerTrainingArguments
from sentence_transformers.sentence_transformer.losses import MultipleNegativesRankingLoss
from sentence_transformers.sentence_transformer.modules import Pooling, Transformer
from sentence_transformers.sentence_transformer.training_args import BatchSamplers

BASE = "indobenchmark/indobert-base-p1"
CARD_BATCHES_PER_EPOCH = 19_644
CARD_WARMUP_STEPS = 9_930
LOCAL_FORMATS = {".csv": "csv", ".tsv": "csv", ".json": "json", ".jsonl": "json", ".parquet": "parquet"}


def load(data, split, config):
    """Load a Hub dataset, or local files by extension."""
    ext = os.path.splitext(data[0])[1].lower()
    if os.path.exists(data[0]) and ext in LOCAL_FORMATS:
        kwargs = {"delimiter": "\t"} if ext == ".tsv" else {}
        return load_dataset(LOCAL_FORMATS[ext], data_files=data, split="train", **kwargs)
    if len(data) > 1:
        raise SystemExit("several --data values are only supported for local files")
    return load_dataset(data[0], config, split=split)


def label_matches(value, wanted, name):
    """True if value is the wanted id or string (e.g. 0, "Berhubungan"), or the English label name."""
    v = str(value).strip().lower()
    return v == str(wanted).strip().lower() or v == name


def nli_to_triplets(ds, premise, hypothesis, label, entail_id, contra_id, seed):
    """Build triplets the way training_nli_v2.py does.

    Every pair is recorded in both directions (premise -> hypothesis and hypothesis -> premise). Each sentence
    with at least one entailment and one contradiction partner then gives two triplets:
    (sentence, random entailment, random contradiction) and (random entailment, sentence, random contradiction).
    """
    rng = random.Random(seed)
    groups = defaultdict(lambda: {"entailment": set(), "contradiction": set()})
    for row in ds:
        p, h, y = row[premise], row[hypothesis], row[label]
        if not p or not h:
            continue
        p, h = p.strip(), h.strip()
        kind = ("entailment" if label_matches(y, entail_id, "entailment")
                else "contradiction" if label_matches(y, contra_id, "contradiction") else None)
        if kind:
            groups[p][kind].add(h)
            groups[h][kind].add(p)

    anchors, positives, negatives = [], [], []
    for s, g in groups.items():
        if not g["entailment"] or not g["contradiction"]:
            continue
        ent, con = sorted(g["entailment"]), sorted(g["contradiction"])  # sorted, so a seed fixes the result
        anchors += [s, rng.choice(ent)]
        positives += [rng.choice(ent), s]
        negatives += [rng.choice(con), rng.choice(con)]
    return Dataset.from_dict({"anchor": anchors, "positive": positives, "negative": negatives})


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", nargs="+", required=True, help="Hub dataset id, or one or more local files")
    ap.add_argument("--format", choices=["nli", "pairs"], required=True)
    ap.add_argument("--config", default=None, help="Hub dataset config name")
    ap.add_argument("--split", default="train")
    ap.add_argument("--premise", default="premise")
    ap.add_argument("--hypothesis", default="hypothesis")
    ap.add_argument("--label", default="label")
    ap.add_argument("--entailment-label", default="0", help="label id or string")
    ap.add_argument("--contradiction-label", default="2", help="label id or string")
    ap.add_argument("--out", required=True)
    ap.add_argument("--base", default=BASE)
    ap.add_argument("--max-seq-length", type=int, default=512)
    ap.add_argument("--epochs", type=int, default=5)
    ap.add_argument("--batch", type=int, default=16)
    ap.add_argument("--lr", type=float, default=2e-5)
    ap.add_argument("--warmup-steps", type=int, default=CARD_WARMUP_STEPS)
    ap.add_argument("--warmup-ratio", type=float, default=None, help="overrides --warmup-steps, e.g. 0.1")
    ap.add_argument("--seed", type=int, default=42, help="unknown for the published model")
    ap.add_argument("--fp16", action="store_true", help="the published model was trained without AMP")
    ap.add_argument("--max-samples", type=int, default=None, help="use the first N training examples, for tests")
    a = ap.parse_args()

    raw = load(a.data, a.split, a.config)
    if a.format == "nli":
        train = nli_to_triplets(raw, a.premise, a.hypothesis, a.label, a.entailment_label, a.contradiction_label, a.seed)
    else:
        cols = raw.column_names[:3]
        train = raw.select_columns(cols)
        train = train.rename_columns(dict(zip(cols, ["anchor", "positive", "negative"][: len(cols)])))
    train = train.shuffle(seed=a.seed)
    if a.max_samples:
        train = train.select(range(min(a.max_samples, len(train))))

    batches = len(train) // a.batch
    total = batches * a.epochs
    warmup = math.ceil(total * a.warmup_ratio) if a.warmup_ratio is not None else a.warmup_steps
    print(f"{len(train):,} training examples ({', '.join(train.column_names)})")
    print(f"{batches:,} batches per epoch (published model: {CARD_BATCHES_PER_EPOCH:,}), "
          f"{total:,} steps, {warmup:,} warmup")

    word = Transformer(a.base, max_seq_length=a.max_seq_length)
    pool = Pooling(word.get_embedding_dimension(), pooling_mode="mean")
    model = SentenceTransformer(modules=[word, pool])
    loss = MultipleNegativesRankingLoss(model, scale=20.0)  # similarity_fct defaults to cos_sim

    args = SentenceTransformerTrainingArguments(
        output_dir=os.path.join(a.out, "checkpoints"),
        num_train_epochs=a.epochs,
        per_device_train_batch_size=a.batch,
        learning_rate=a.lr,
        weight_decay=0.01,
        max_grad_norm=1.0,
        optim="adamw_torch",
        lr_scheduler_type="linear",  # WarmupLinear
        warmup_steps=warmup,
        batch_sampler=BatchSamplers.NO_DUPLICATES,  # NoDuplicatesDataLoader
        dataloader_drop_last=True,  # NoDuplicatesDataLoader has len(data) // batch_size batches
        fp16=a.fp16,
        seed=a.seed,
        save_strategy="epoch",
        save_total_limit=1,
        logging_steps=100,
        report_to="none",
    )
    trainer = SentenceTransformerTrainer(model=model, args=args, train_dataset=train, loss=loss)
    trainer.train()

    final = os.path.join(a.out, "final")
    model.save(final)
    print(f"saved to {final}")


if __name__ == "__main__":
    main()

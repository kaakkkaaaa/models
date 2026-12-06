"""Train an Indonesian DPR question/context encoder pair with Haystack 1.x.

RECONSTRUCTION. The scripts that trained the published models (2022 for the single pair, 2023 for the multiset
pair) were not kept. This script was rebuilt on 2026-12-06 from what the models and their Haystack evaluation
logs show, using the Haystack 1.26.4 API:

  known from the models / eval logs        assumed (Haystack defaults or guesses)
  ------------------------------------     ---------------------------------------------------------
  base model cahya/bert-base-indonesian-1.5G   learning rate 1e-5, warmup 100 steps, AdamW, no AMP
  batch size 16                                epochs (default 3 here), evaluate_every
  1 positive + 1 hard negative per question    max_seq_len 64 (query) / 256 (passage), embed_title=True
  dev set: translated SQuAD v2.0 dev (single),
           + firqaaa/indo-biencoder-nq-dev (multiset)

Batch size 16 is known because Haystack evaluates with the training batch size, and the dev supports in the
model cards fit batches of 16 questions with 2 passages each. The single pair's log was written after 12,000
batches and the multiset pair's after 27,288, but neither number fixes the epoch count.

Data must be in the DPR / Haystack format: a JSON list of {"question", "positive_ctxs", "hard_negative_ctxs"},
with passages as {"title", "text"}. Haystack reads only those fields (answers are ignored), takes the first positive
and a random hard negative per question, and pads a missing hard negative with an empty passage.
- SQuAD v2.0 (translated): convert with Haystack's haystack/utils/squad_to_dpr.py.
- NQ: train.json from firqaaa/indo-biencoder-nq-train, dev.json from firqaaa/indo-biencoder-nq-dev.

Haystack saves both encoders with plain BERT weight names. Run ../hub/make_safetensors.py on the output before
loading it with transformers' DPRQuestionEncoder / DPRContextEncoder.

Setup (Python 3.10; tested for a few steps on 2026-12-06 with these versions):
    pip install "farm-haystack[inference,metrics]==1.26.4" "transformers==4.46.3" "torch==2.5.1" "numpy<2"
(Haystack 1.26.4 imports transformers.modeling_utils.SequenceSummary, which later 4.x versions removed.)

Usage:
    # single pair: SQuAD only
    python train_dpr.py --train squad-train-dpr.json --dev squad-dev-dpr.json --out runs/single
    # multiset pair: SQuAD + NQ (the files of each split are concatenated)
    python train_dpr.py --train squad-train-dpr.json nq/train.json --dev squad-dev-dpr.json nq/dev.json --out runs/multiset
"""
import argparse
import json
import os

import torch.distributed as dist
from haystack.document_stores import InMemoryDocumentStore
from haystack.nodes import DensePassageRetriever

# Haystack 1.x's DPR loss calls torch.distributed.get_rank() and only catches RuntimeError, but torch >= 2.1 raises
# ValueError when no process group exists. Single-process training needs no process group, so report
# torch.distributed as unavailable, which is the branch Haystack takes for "not distributed".
if dist.is_available() and not dist.is_initialized():
    dist.is_available = lambda: False

BASE = "cahya/bert-base-indonesian-1.5G"


def merge(paths, out_path):
    """Concatenate DPR-format files, in the order given."""
    rows = []
    for p in paths:
        with open(p) as f:
            rows.extend(json.load(f))
    with open(out_path, "w") as f:
        json.dump(rows, f, ensure_ascii=False)
    print(f"{out_path}: {len(rows):,} questions from {len(paths)} file(s)")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--train", nargs="+", required=True)
    ap.add_argument("--dev", nargs="+", required=True)
    ap.add_argument("--out", required=True, help="save_dir; the encoders go to OUT/query_encoder and OUT/passage_encoder")
    ap.add_argument("--base", default=BASE)
    ap.add_argument("--epochs", type=int, default=3, help="unknown for the published models; 3 is Haystack's default")
    ap.add_argument("--batch", type=int, default=16)
    ap.add_argument("--lr", type=float, default=1e-5)
    ap.add_argument("--evaluate-every", type=int, default=1000)
    ap.add_argument("--max-samples", type=int, default=None, help="for a quick smoke test")
    a = ap.parse_args()

    data_dir = os.path.join(a.out, "data")
    os.makedirs(data_dir, exist_ok=True)
    merge(a.train, os.path.join(data_dir, "train.json"))
    merge(a.dev, os.path.join(data_dir, "dev.json"))

    retriever = DensePassageRetriever(
        document_store=InMemoryDocumentStore(),
        query_embedding_model=a.base,
        passage_embedding_model=a.base,
        max_seq_len_query=64,
        max_seq_len_passage=256,
        embed_title=True,
    )
    retriever.train(
        data_dir=data_dir,
        train_filename="train.json",
        dev_filename="dev.json",
        test_filename=None,
        max_samples=a.max_samples,
        batch_size=a.batch,
        embed_title=True,
        num_positives=1,
        num_hard_negatives=1,
        n_epochs=a.epochs,
        learning_rate=a.lr,
        evaluate_every=a.evaluate_every,
        save_dir=a.out,
        query_encoder_save_dir="query_encoder",
        passage_encoder_save_dir="passage_encoder",
    )


if __name__ == "__main__":
    main()

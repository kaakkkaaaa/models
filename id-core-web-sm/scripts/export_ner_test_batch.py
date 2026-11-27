"""Export the UD test sentences as the batch for manual 18-label NER annotation.

Usage: python scripts/export_ner_test_batch.py ASSETS_UD_DIR OUT_DIR

Why UD test sentences: annotating NER on text that already has gold UD
annotation gives one test set with every layer on the same sentences, like
OntoNotes. The sentences are already frozen and licensed CC BY-SA.

Outputs (one JSON object per line):
  batch-1-gsd-test.jsonl    557 sentences, web/news  (annotate first)
  batch-2-csui-test.jsonl   374 sentences, news      (annotate first)
  batch-3-pud-test.jsonl   1000 sentences, translated news + Wikipedia (optional)
  double-annotation-ids.txt 200 sentence ids from batches 1-2 for a second annotator

Record format: {"id", "source", "text", "spans": []}
  spans: [{"start": int, "end": int, "label": str}] - character offsets into
  "text", end exclusive. The batch files are frozen and stay empty: annotators
  save their own copies with "spans" filled in to annotation/ner-test/annotated/.
  See docs/03-ner-guideline.md and docs/04-test-sets.md.
"""

from __future__ import annotations

import json
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from common import read_conllu  # noqa: E402

BATCHES = [
    ("batch-1-gsd-test.jsonl", "id_gsd-ud-test.conllu", "ud-gsd-test"),
    ("batch-2-csui-test.jsonl", "id_csui-ud-test.conllu", "ud-csui-test"),
    ("batch-3-pud-test.jsonl", "id_pud-ud-test.conllu", "ud-pud-test"),
]
DOUBLE_N = 200
SEED = 13


def main(src: Path, out: Path) -> None:
    out.mkdir(parents=True, exist_ok=True)
    first_two = []
    for fname, conllu, source in BATCHES:
        recs = [{"id": s.sent_id, "source": source, "text": s.text, "spans": []} for s in read_conllu(src / conllu)]
        with open(out / fname, "w", encoding="utf8") as fh:
            for r in recs:
                fh.write(json.dumps(r, ensure_ascii=False) + "\n")
        if not fname.startswith("batch-3"):
            first_two += [r["id"] for r in recs]
        print(f"{fname}: {len(recs)} sentences")
    ids = sorted(random.Random(SEED).sample(first_two, DOUBLE_N))
    (out / "double-annotation-ids.txt").write_text("\n".join(ids) + "\n")
    print(f"double-annotation-ids.txt: {len(ids)} ids")


if __name__ == "__main__":
    main(Path(sys.argv[1]), Path(sys.argv[2]))

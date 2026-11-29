"""Export UD sentences for 18-label NER annotation by Claude: a dev set and
extra training text (docs/12-ner18-claude-data.md).

Usage: python scripts/export_ner_claude_batches.py ASSETS_UD_DIR OUT_DIR [--train-n 2000]

Outputs (project format, {"id", "source", "text", "spans": []}):
  dev/gsd-dev.jsonl         UD GSD dev sentences (540 after the filter below)
  dev/csui-heldout.jsonl    200 UD CSUI train sentences, held out from NER training,
                            so the dev set covers news like the test set does
  train/ud-train.jsonl      the other CSUI train sentences plus a sample of GSD
                            train, TRAIN_N sentences in all

Why UD text: it matches the NER-18 test set's domains (GSD: Wikipedia-like
web text, CSUI: news), is licensed CC BY-SA, and the UD splits are disjoint
from the UD test sets. But news treebanks repeat stories across splits, so any
sentence sharing a run of 5 words with a UD test sentence (GSD, CSUI or PUD)
is dropped. That is strict (stock phrases such as "pada periode yang sama
tahun lalu" also trigger it), which is the safe side. Seeded, so the output
is reproducible.
"""

from __future__ import annotations

import argparse
import json
import random
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from common import read_conllu  # noqa: E402

SEED = 0
CSUI_DEV_N = 200
NGRAM = 5


def grams(text: str) -> set[tuple[str, ...]]:
    w = re.findall(r"\w+", text.lower())
    return {tuple(w[i:i + NGRAM]) for i in range(len(w) - NGRAM + 1)}


def s_id_has_treebank(source: str) -> bool:
    return source.startswith("ud-csui")      # CSUI ids are "csui-train-N"; GSD ids are "train-sN"


def recs(path: Path, source: str) -> list[dict]:
    prefix = "" if s_id_has_treebank(source) else source.split("-")[1] + "-"
    return [{"id": prefix + s.sent_id, "source": source, "text": s.text, "spans": []} for s in read_conllu(path)]


def write(path: Path, rows: list[dict]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding="utf8") as fh:
        for r in rows:
            fh.write(json.dumps(r, ensure_ascii=False) + "\n")
    print(f"{path}: {len(rows)} sentences")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("src", type=Path)
    ap.add_argument("out", type=Path)
    ap.add_argument("--train-n", type=int, default=2000)
    a = ap.parse_args()
    test_grams = set().union(*(grams(s.text) for f in ("id_gsd-ud-test.conllu", "id_csui-ud-test.conllu",
                                                        "id_pud-ud-test.conllu") for s in read_conllu(a.src / f)))

    def clean(rows):
        kept = [r for r in rows if r["text"].strip() and not grams(r["text"]) & test_grams]
        print(f"  {rows[0]['source']}: dropped {len(rows) - len(kept)} of {len(rows)} (share {NGRAM} words with a test sentence)")
        return kept

    gsd_dev = clean(recs(a.src / "id_gsd-ud-dev.conllu", "ud-gsd-dev"))
    csui = clean(recs(a.src / "id_csui-ud-train.conllu", "ud-csui-train"))
    gsd = clean(recs(a.src / "id_gsd-ud-train.conllu", "ud-gsd-train"))
    rng = random.Random(SEED)
    rng.shuffle(csui)
    csui_dev, csui_train = csui[:CSUI_DEV_N], csui[CSUI_DEV_N:]
    gsd_train = rng.sample(gsd, a.train_n - len(csui_train))
    write(a.out / "dev" / "gsd-dev.jsonl", gsd_dev)
    write(a.out / "dev" / "csui-heldout.jsonl", sorted(csui_dev, key=lambda r: r["id"]))
    write(a.out / "train" / "ud-train.jsonl", csui_train + gsd_train)


if __name__ == "__main__":
    main()

"""Hold out part of UD CSUI train as a CSUI dev set (CSUI has no dev split).

Usage: python scripts/split_csui_heldout.py UD_TRAIN.spacy CSUI_TRAIN.conllu OUT_TRAIN.spacy OUT_HELDOUT.spacy [--n 20]

UD_TRAIN.spacy is GSD + CSUI train (documents of ~10 sentences). Documents
whose sentences are mostly CSUI train sentences are CSUI; N of them (seed 0)
go to OUT_HELDOUT, the rest of the file to OUT_TRAIN. Used to choose the
standalone sentence splitter on CSUI as well as GSD (docs/10, follow-up).
"""

from __future__ import annotations

import argparse
import random
import sys
from pathlib import Path

import spacy
from spacy.tokens import DocBin

sys.path.insert(0, str(Path(__file__).parent))
from common import read_conllu  # noqa: E402


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("train"); ap.add_argument("csui_conllu"); ap.add_argument("out_train"); ap.add_argument("out_heldout")
    ap.add_argument("--n", type=int, default=20)
    a = ap.parse_args()
    csui = {s.text.strip() for s in read_conllu(Path(a.csui_conllu))}
    docs = list(DocBin().from_disk(a.train).get_docs(spacy.blank("id").vocab))
    is_csui = [sum(s.text.strip() in csui for s in d.sents) > len(list(d.sents)) / 2 for d in docs]
    csui_idx = [i for i, c in enumerate(is_csui) if c]
    held = set(random.Random(0).sample(csui_idx, a.n))
    train, heldout = DocBin(), DocBin()
    for i, d in enumerate(docs):
        (heldout if i in held else train).add(d)
    train.to_disk(a.out_train)
    heldout.to_disk(a.out_heldout)
    print(f"{len(docs)} docs ({len(csui_idx)} CSUI): {len(train)} -> {a.out_train}, {len(heldout)} held out -> {a.out_heldout} "
          f"({sum(len(list(d.sents)) for i, d in enumerate(docs) if i in held)} sentences)")


if __name__ == "__main__":
    main()

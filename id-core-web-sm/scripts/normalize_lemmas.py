"""Rewrite gold lemma casing to one convention (UD/spaCy style), for training
and dev data only.

Usage: python scripts/normalize_lemmas.py IN.spacy OUT.spacy

PROPN: if the lemma equals the form ignoring case, the lemma becomes the form
as written (GSD writes `jakarta`, CSUI `Jakarta`; both become `Jakarta`).
SYM and X: unchanged. Everything else: lowercased (CSUI capitalises some
sentence-initial common nouns, e.g. `Penerimaan`). Frozen test sets are never
rewritten: they keep each treebank's own convention (docs/09-lemmatizer.md).
"""

from __future__ import annotations

import collections
import sys

import spacy
from spacy.tokens import DocBin


def main(src: str, out: str) -> None:
    vocab = spacy.blank("id").vocab
    db, changed = DocBin(store_user_data=True), collections.Counter()
    for doc in DocBin().from_disk(src).get_docs(vocab):
        for t in doc:
            lem = t.lemma_
            if not lem or lem == "_":
                continue
            if t.pos_ == "PROPN":
                new = t.text if lem.lower() == t.text.lower() else lem
            elif t.pos_ in ("SYM", "X"):
                new = lem
            else:
                new = lem.lower()
            if new != lem:
                changed[t.pos_ if t.pos_ == "PROPN" else "other"] += 1
                t.lemma_ = new
        db.add(doc)
    db.to_disk(out)
    print(f"{src}: lemmas changed {dict(changed)} -> {out}")


if __name__ == "__main__":
    main(*sys.argv[1:3])

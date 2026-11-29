"""Data for the id_lemma_fallback component (scripts/id_lemma.py).

Usage: python scripts/build_lemma_data.py OUT_JSON UD_TRAIN.spacy

- seen: lowercased forms in the UD training data (the trained lemmatizer has
  learned these; the fallback leaves them alone).
- lookup: spaCy's Indonesian lemma lookup table (spacy-lookups-data, MIT),
  lowercased.
- roots: UD training lemmas plus the lookup table's lemma values, lowercased.
- redup_keep: full reduplications X-X whose training lemma is the whole form
  more often than the half (lexicalised); one noisy annotation is not enough.
- train_lemma: the most frequent lowercased training lemma of each
  non-hyphenated form (not PROPN, PUNCT, SYM, NUM, X), used for the half of a
  reduplication.

Only training data is read; frozen test sets are never used.
"""

from __future__ import annotations

import collections
import gzip
import json
import os
import sys
from pathlib import Path

import spacy
import spacy_lookups_data
from spacy.tokens import DocBin


def main(out: str, train: str) -> None:
    vocab = spacy.blank("id").vocab
    seen, roots, redup_keep = set(), set(), set()
    form_lemmas = collections.defaultdict(collections.Counter)
    redup_votes = collections.defaultdict(collections.Counter)
    for doc in DocBin().from_disk(train).get_docs(vocab):
        for t in doc:
            low = t.text.lower()
            seen.add(low)
            if t.lemma_ and t.lemma_ != "_" and t.pos_ not in ("PUNCT", "SYM", "NUM", "X", "PROPN"):
                roots.add(t.lemma_.lower())
                if "-" not in low:
                    form_lemmas[low][t.lemma_.lower()] += 1
            if low.count("-") == 1 and low.split("-")[0] == low.split("-")[1]:
                lem = t.lemma_.lower()
                redup_votes[low]["whole" if lem == low else "half" if lem == low.split("-")[0] else "other"] += 1
    # lexicalised: the whole form is the lemma more often than the half (masing-masing, undang-undang);
    # a single noisy annotation does not make a form lexicalised
    redup_keep = {f for f, v in redup_votes.items() if v["whole"] > v["half"]}
    table = json.load(gzip.open(Path(os.path.dirname(spacy_lookups_data.__file__)) / "data/id_lemma_lookup.json.gz"))
    lookup = {k.lower(): v.lower() for k, v in table.items()}
    roots |= set(lookup.values())
    roots = {r for r in roots if r.isalpha() and len(r) >= 3}
    train_lemma = {f: c.most_common(1)[0][0] for f, c in form_lemmas.items()}
    Path(out).parent.mkdir(parents=True, exist_ok=True)
    Path(out).write_text(json.dumps({"seen": sorted(seen), "lookup": lookup, "redup_keep": sorted(redup_keep),
                                     "train_lemma": train_lemma, "roots": sorted(roots)}, ensure_ascii=False), encoding="utf8")
    print(f"seen {len(seen):,}, lookup {len(lookup):,}, roots {len(roots):,}, redup_keep {len(redup_keep)}, train_lemma {len(train_lemma):,} -> {out}")


if __name__ == "__main__":
    main(*sys.argv[1:3])

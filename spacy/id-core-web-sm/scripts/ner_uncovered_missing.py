"""Mark tokens of the 3-label NER sources that nothing labelled as "unknown"
(missing) instead of "not an entity" (O), so the model is not taught that an
unlabelled name is not an entity (docs/12-ner18-claude-data.md).

Usage: python scripts/ner_uncovered_missing.py IN.spacy OUT.spacy [--mode caps|all|none] [--labels-missing L1,L2,...]

The 18-label training data built by `build-ner18` (scripts/llm_ner.py merge-v2)
has gold PERSON/ORG/place spans, LLM-classified NERP spans and rule spans;
every other token is O. A book title, law, nationality or product that the
rules and the LLM missed is therefore a negative example. In spaCy, missing
tokens get no loss, so marking them missing removes those false negatives.

--mode caps (default): O tokens that start with an uppercase letter, are not
  the first token of the sentence, and are alphabetic (names of works, laws,
  products, events, nationalities...) become missing, together with lowercase
  connecting words between two such tokens ("Bumi dan Manusia" stays one run).
--mode all: every O token becomes missing (only labelled spans are supervised).

--mode none: O tokens stay O.
--labels-missing: entities with these labels become missing too (used for the
  rule-made DATE/TIME/number labels, whose boundaries differ from guideline v0.2).

Other entities and missing tokens are unchanged.
"""

from __future__ import annotations

import argparse
import collections
from pathlib import Path

import spacy
from spacy.tokens import DocBin

CONNECT = {"dan", "dari", "di", "ke", "yang", "untuk", "tentang", "de", "van", "der", "of", "the", "and", "&", "-"}


def candidates(doc) -> set[int]:
    sent_start = {s.start for s in doc.sents} if doc.has_annotation("SENT_START") else {0}
    caps = {t.i for t in doc if t.ent_iob_ == "O" and t.i not in sent_start and t.text[:1].isupper() and t.is_alpha}
    # bridge connecting words between two capitalised O tokens
    bridge = set()
    for t in doc:
        if t.i in caps:
            j = t.i + 1
            while j < len(doc) and doc[j].ent_iob_ == "O" and doc[j].lower_ in CONNECT:
                j += 1
            if j < len(doc) and j in caps and j > t.i + 1:
                bridge.update(range(t.i + 1, j))
    return caps | bridge


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("src", type=Path)
    ap.add_argument("out", type=Path)
    ap.add_argument("--mode", choices=["caps", "all", "none"], default="caps")
    ap.add_argument("--labels-missing", default="")
    a = ap.parse_args()
    nlp = spacy.blank("id")
    db, n, total = DocBin(), collections.Counter(), 0
    for doc in DocBin().from_disk(a.src).get_docs(nlp.vocab):
        total += len(doc)
        if a.mode == "all":
            new_missing = {t.i for t in doc if t.ent_iob_ == "O"}
        elif a.mode == "caps":
            new_missing = candidates(doc)
        else:
            new_missing = set()
        drop = set(filter(None, a.labels_missing.split(",")))
        kept = [e for e in doc.ents if e.label_ not in drop]
        for e in doc.ents:
            if e.label_ in drop:
                new_missing.update(range(e.start, e.end))
                n["entities -> missing"] += 1
        missing = new_missing | {t.i for t in doc if t.ent_iob_ == ""}
        n["now missing"] += len(new_missing)
        doc.set_ents(kept, missing=[doc[i:i + 1] for i in sorted(missing)], default="outside")
        db.add(doc)
    a.out.parent.mkdir(parents=True, exist_ok=True)
    db.to_disk(a.out)
    print(f"{a.src.name}: {len(db)} docs, {n['now missing']:,} of {total:,} tokens -> missing "
          f"(mode {a.mode}; {n['entities -> missing']:,} entities of dropped labels) -> {a.out}")


if __name__ == "__main__":
    main()

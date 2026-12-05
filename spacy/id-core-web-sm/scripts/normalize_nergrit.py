"""Bring NERGRIT's training labels in line with guideline v0.2 where NERGRIT
is inconsistent with itself or with the other sources (docs/14-nergrit-check.md).

Usage: python scripts/normalize_nergrit.py IN.spacy OUT.spacy

Two systematic differences, both measured on NERGRIT's own data:
- Schools and universities (SMA/SMP/SMK/SD..., Universitas, Sekolah, Institut,
  Akademi, Politeknik, Madrasah, Pondok Pesantren, College, University...)
  are PLACE (here GPE/LOC/FAC after split_place) about as often as ORG in
  NERGRIT train (124 vs 112). NER UI and NER UGM use ORG, and so does the
  guideline. -> ORG. (In the build-ner18 output these PLACE spans are already
  missing, because split_place could not type them as GPE/LOC/FAC, so on that
  data this rule changes nothing; it matters for the raw corpus/ner files.)
- Place spans that start with a lowercase generic head (`kecamatan X`,
  `kota Y`, `sungai Z`; 150 spans) include the head; the guideline (D6) and
  the other sources leave it out. -> the head tokens are removed from the span
  (they become O). A span that would become empty is dropped.

Only entity labels and boundaries change; text, tokens and missing tokens stay.
"""

from __future__ import annotations

import re
import sys
from collections import Counter

import spacy
from spacy.tokens import DocBin, Span

PLACE = {"GPE", "LOC", "FAC", "PLACE"}
SCHOOL = re.compile(r"^(SMA|SMP|SMK|SMU|SD|SDN|SMPN|SMAN|SMKN|MTs|MAN|MI|Universitas|Sekolah|Institut|Akademi|"
                    r"Politeknik|Madrasah|Pondok|Pesantren|College|University|School|STM|SPG|IKIP|Kweekschool|UIN|IAIN)\b")
HEADS = {"kecamatan", "kabupaten", "kota", "desa", "provinsi", "kelurahan", "dusun", "pulau", "gunung", "sungai",
         "jalan", "danau", "selat", "teluk", "daerah", "wilayah", "kampung"}


def main(src: str, out: str) -> None:
    vocab = spacy.blank("id").vocab
    db, n = DocBin(), Counter()
    for doc in DocBin().from_disk(src).get_docs(vocab):
        missing = [doc[t.i:t.i + 1] for t in doc if t.ent_iob_ == ""]
        ents = []
        for e in doc.ents:
            start, label = e.start, e.label_
            if label in PLACE and SCHOOL.match(e.text):
                label = "ORG"
                n["school -> ORG"] += 1
            elif label in PLACE:
                while start < e.end and doc[start].text in HEADS:   # lowercase only: capitalised heads stay (rule 6)
                    start += 1
                if start != e.start:
                    n["lowercase head removed"] += 1
            if start < e.end:
                ents.append(Span(doc, start, e.end, label=label))
            else:
                n["span dropped"] += 1
        doc.set_ents(ents, missing=missing, default="outside")
        db.add(doc)
    db.to_disk(out)
    print(f"{src}: {len(db)} docs, {dict(n)} -> {out}")


if __name__ == "__main__":
    main(*sys.argv[1:3])

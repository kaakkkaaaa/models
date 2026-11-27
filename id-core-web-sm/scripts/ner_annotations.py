"""Tools for the manually annotated NER-18 test set.

Usage:
  python scripts/ner_annotations.py validate FILE.jsonl
  python scripts/ner_annotations.py agreement ANNOTATOR_A.jsonl ANNOTATOR_B.jsonl
  python scripts/ner_annotations.py to-spacy FILE.jsonl [FILE.jsonl ...] OUT.spacy

Accepts the project format ({"text", "spans": [{"start","end","label"}]}) and
Doccano's ({"text", "label": [[start, end, label], ...]}).
"""

from __future__ import annotations

import collections
import json
import sys
from pathlib import Path

LABELS = ["PERSON", "NORP", "FAC", "ORG", "GPE", "LOC", "PRODUCT", "EVENT", "WORK_OF_ART",
          "LAW", "LANGUAGE", "DATE", "TIME", "PERCENT", "MONEY", "QUANTITY", "ORDINAL", "CARDINAL"]


def load(path: str) -> dict[str, dict]:
    recs = {}
    for i, line in enumerate(open(path, encoding="utf8")):
        r = json.loads(line)
        spans = r.get("spans")
        if spans is None:
            spans = [{"start": s, "end": e, "label": l} for s, e, l in r.get("label", [])]
        r["spans"] = spans
        recs[str(r.get("id", i))] = r
    return recs


def validate(path: str) -> int:
    errors = 0
    for rid, r in load(path).items():
        text, spans = r["text"], sorted(r["spans"], key=lambda s: s["start"])
        for s in spans:
            frag = text[s["start"]:s["end"]]
            if s["label"] not in LABELS:
                print(f"{rid}: unknown label {s['label']!r}"); errors += 1
            if not frag or frag != frag.strip():
                print(f"{rid}: span {s} has empty or untrimmed text {frag!r}"); errors += 1
        for a, b in zip(spans, spans[1:]):
            if b["start"] < a["end"]:
                print(f"{rid}: overlapping spans {a} {b}"); errors += 1
    print(f"{path}: {errors} problem(s)")
    return errors


def agreement(path_a: str, path_b: str) -> None:
    a, b = load(path_a), load(path_b)
    common = sorted(set(a) & set(b))
    tp, fa, fb = collections.Counter(), collections.Counter(), collections.Counter()
    for rid in common:
        sa = {(s["start"], s["end"], s["label"]) for s in a[rid]["spans"]}
        sb = {(s["start"], s["end"], s["label"]) for s in b[rid]["spans"]}
        for s in sa & sb: tp[s[2]] += 1
        for s in sa - sb: fa[s[2]] += 1
        for s in sb - sa: fb[s[2]] += 1

    def f1(t, x, y):
        return 2 * t / (2 * t + x + y) if t + x + y else float("nan")

    print(f"{len(common)} sentences annotated by both")
    print(f"{'label':12} {'both':>5} {'only A':>6} {'only B':>6} {'F1':>6}")
    for lab in LABELS:
        if tp[lab] + fa[lab] + fb[lab]:
            print(f"{lab:12} {tp[lab]:5} {fa[lab]:6} {fb[lab]:6} {f1(tp[lab], fa[lab], fb[lab]):6.3f}")
    T, A, B = sum(tp.values()), sum(fa.values()), sum(fb.values())
    print(f"{'ALL':12} {T:5} {A:6} {B:6} {f1(T, A, B):6.3f}  (exact span + label match)")


def to_spacy(paths: list[str], out: str) -> None:
    import spacy
    from spacy.tokens import DocBin

    nlp = spacy.blank("id")
    db, bad = DocBin(), 0
    for p in paths:
        for rid, r in load(p).items():
            doc = nlp.make_doc(r["text"])
            ents = []
            for s in r["spans"]:
                span = doc.char_span(s["start"], s["end"], label=s["label"], alignment_mode="expand")
                if span is None or span.text != r["text"][s["start"]:s["end"]]:
                    bad += 1  # boundary inside a token: tokenizer cannot represent it exactly
                if span is not None:
                    ents.append(span)
            doc.set_ents(spacy.util.filter_spans(ents), default="outside")
            db.add(doc)
    db.to_disk(out)
    print(f"Wrote {len(db)} docs to {out}; {bad} span(s) did not match token boundaries exactly (expanded)")


if __name__ == "__main__":
    cmd, args = sys.argv[1], sys.argv[2:]
    if cmd == "validate":
        sys.exit(1 if validate(args[0]) else 0)
    elif cmd == "agreement":
        agreement(args[0], args[1])
    elif cmd == "to-spacy":
        to_spacy(args[:-1], args[-1])
    else:
        sys.exit(__doc__)

"""Tools for the manually annotated NER-18 test set.

Usage:
  python scripts/ner_annotations.py validate FILE.jsonl
  python scripts/ner_annotations.py agreement ANNOTATOR_A.jsonl ANNOTATOR_B.jsonl
  python scripts/ner_annotations.py to-spacy FILE.jsonl [FILE.jsonl ...] OUT.spacy [--tokenizer MODEL]
      --tokenizer: tokenize with MODEL's tokenizer (e.g. the released pipeline, whose
      UD-style tokenizer splits clitics), so gold spans fall on the tokens the
      pipeline predicts on. Default: spaCy's blank Indonesian tokenizer.
  python scripts/ner_annotations.py resolve RAW.jsonl BATCH.jsonl OUT.jsonl
      Turns entity strings ({"id", "entities": [{"text", "label", "n"}]}, n = which
      occurrence of the string in the sentence, 1-based, default 1) into character
      offsets in the project format, using the sentence text from BATCH.jsonl.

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


def to_spacy(paths: list[str], out: str, tokenizer: str | None = None) -> None:
    import spacy
    from spacy.tokens import DocBin

    if tokenizer:
        sys.path.insert(0, str(Path(__file__).parent))
        import id_lemma, id_rules, id_tokenizer  # noqa: F401  (custom components of the pipeline)
        nlp = spacy.load(tokenizer)
    else:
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


CLITICS = ("nya", "ku", "mu", "lah", "kah", "pun")


def _at_boundary(text: str, start: int, end: int) -> bool:
    """The match is a whole word (or words), or a word followed by a clitic."""
    if start > 0 and text[start - 1].isalnum():
        return False
    if end < len(text) and text[end].isalnum():
        rest = text[end:]
        tail = len(rest) - len(rest.lstrip("abcdefghijklmnopqrstuvwxyz"))
        return rest[:tail] in CLITICS
    return True


def _locate(text: str, frag: str, n: int) -> int:
    """Start of the n-th occurrence of frag. Occurrences inside a longer word
    ("10" in "110.000") are skipped, whether or not the annotator counted them."""
    raw, i = [], text.find(frag)
    while i >= 0:
        raw.append(i)
        i = text.find(frag, i + 1)
    whole = [i for i in raw if _at_boundary(text, i, i + len(frag))]
    if len(raw) >= n and raw[n - 1] in whole:
        return raw[n - 1]
    if len(whole) >= n:
        return whole[n - 1]
    return raw[n - 1] if len(raw) >= n else -1


def resolve(raw: str, batch: str, out: str) -> int:
    texts = {r["id"]: r["text"] for r in map(json.loads, open(batch, encoding="utf8"))}
    problems, recs = 0, []
    for line in open(raw, encoding="utf8"):
        if not line.strip():
            continue
        r = json.loads(line)
        text = texts.get(r["id"])
        if text is None:
            print(f"{r['id']}: id not in {batch}"); problems += 1
            continue
        spans = []
        for e in r.get("entities", []):
            frag, n = e["text"], int(e.get("n", 1))
            start = _locate(text, frag, n) if frag else -1
            if start < 0:
                print(f"{r['id']}: {frag!r} (occurrence {n}) not found"); problems += 1
                continue
            if e["label"] not in LABELS:
                print(f"{r['id']}: unknown label {e['label']!r}"); problems += 1
                continue
            spans.append({"start": start, "end": start + len(frag), "label": e["label"]})
        spans.sort(key=lambda s: s["start"])
        for a, b in zip(spans, spans[1:]):
            if b["start"] < a["end"]:
                print(f"{r['id']}: overlapping {text[a['start']:a['end']]!r} / {text[b['start']:b['end']]!r}"); problems += 1
        rec = {"id": r["id"], "text": text, "spans": spans}
        if r.get("note"):
            rec["note"] = r["note"]
        recs.append(rec)
    missing = set(texts) - {r["id"] for r in recs}
    if out != "-":
        with open(out, "w", encoding="utf8") as f:
            for rec in recs:
                f.write(json.dumps(rec, ensure_ascii=False) + "\n")
    print(f"{raw}: {len(recs)} sentences, {sum(len(r['spans']) for r in recs)} spans, "
          f"{problems} problem(s), {len(missing)} sentence(s) of the batch not in RAW")
    return problems


if __name__ == "__main__":
    cmd, args = sys.argv[1], sys.argv[2:]
    if cmd == "validate":
        sys.exit(1 if validate(args[0]) else 0)
    elif cmd == "agreement":
        agreement(args[0], args[1])
    elif cmd == "resolve":
        sys.exit(1 if resolve(*args[:3]) else 0)
    elif cmd == "to-spacy":
        tok = None
        if "--tokenizer" in args:
            i = args.index("--tokenizer")
            tok = args[i + 1]
            args = args[:i] + args[i + 2:]
        to_spacy(args[:-1], args[-1], tok)
    else:
        sys.exit(__doc__)

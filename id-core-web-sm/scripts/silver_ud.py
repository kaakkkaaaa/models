"""Agreement-filtered silver dependency trees (tri-training style).

Usage:
  python scripts/silver_ud.py prepare LEXICON_JSON OUT_JSONL [--max N]
      Raw sentences: SINGGALANG Wikipedia text (already deduplicated against
      every frozen test set by convert_ner.py), tokenized with the UD-style
      tokenizer, 5-40 tokens, minus any sentence also in UD train.
  python scripts/silver_ud.py spacy-parse SPACY_MODEL IN_JSONL OUT_JSONL
  python scripts/silver_ud.py select SPACY_JSONL STANZA_JSONL OUT.spacy [--min-agree 1.0]
      Keep sentences where both parsers agree on head + label for at least
      --min-agree of the tokens (1.0 = the whole tree). Only agreed arcs are
      written; the others are left missing (spaCy supports partial trees).
      Only arcs are written (POS/lemmas/features missing). Sentences are
      one per document (grouping partial trees hurt; see docs/06-phase-2.md).
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import spacy
from spacy.tokens import Doc, DocBin

sys.path.insert(0, str(Path(__file__).parent))
import id_tokenizer  # noqa: E402,F401
from common import read_conllu, sentence_key  # noqa: E402
from frozen import frozen_keys  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent


def prepare(lexicon: str, out: Path, max_n: int | None) -> None:
    nlp = spacy.blank("id")
    nlp.tokenizer = id_tokenizer.IndonesianUDTokenizer(nlp)
    nlp.tokenizer.initialize(lexicon_path=lexicon)
    skip = frozen_keys()
    for f in ["id_gsd-ud-train.conllu", "id_gsd-ud-dev.conllu", "id_csui-ud-train.conllu"]:
        skip |= {sentence_key(s.words) for s in read_conllu(ROOT / "assets/ud" / f)}
    vocab = spacy.blank("id").vocab
    n = kept = 0
    seen = set()
    with open(out, "w", encoding="utf8") as fh:
        for src in DocBin().from_disk(ROOT / "corpus/ner/singgalang-train.spacy").get_docs(vocab):
            n += 1
            doc = nlp(src.text)
            words = [t.text for t in doc]
            key = sentence_key(words)
            alpha = sum(w[:1].isalpha() for w in words) / max(len(words), 1)
            if not (5 <= len(words) <= 40) or alpha < 0.6 or key in skip or key in seen:
                continue
            seen.add(key)
            fh.write(json.dumps({"id": f"sgl-{n}", "words": words,
                                 "spaces": [bool(t.whitespace_) for t in doc]}, ensure_ascii=False) + "\n")
            kept += 1
            if max_n and kept >= max_n:
                break
    print(f"{kept} of {n} sentences kept -> {out}")


def spacy_parse(model: str, src: Path, out: Path) -> None:
    nlp = spacy.load(model)
    rows = [json.loads(l) for l in open(src, encoding="utf8")]
    docs = (Doc(nlp.vocab, words=r["words"], spaces=r["spaces"]) for r in rows)
    with open(out, "w", encoding="utf8") as fh:
        for r, doc in zip(rows, nlp.pipe(docs, batch_size=256)):
            # one sentence per row; if the parser split it, heads still index within the doc
            fh.write(json.dumps({"id": r["id"], "words": r["words"], "spaces": r["spaces"],
                                 "upos": [t.pos_ for t in doc],
                                 "heads": [0 if t.head.i == t.i else t.head.i + 1 for t in doc],
                                 "deps": ["root" if t.dep_ == "ROOT" else t.dep_ for t in doc],
                                 "n_sents": len(list(doc.sents))}, ensure_ascii=False) + "\n")
    print(f"parsed {len(rows)} sentences -> {out}")


def group_doc(vocab, group):
    """Pseudo-document of several sentences (like convert_ud.py), so the parser sees sentence boundaries."""
    words, spaces, heads, deps, starts = [], [], [], [], []
    for w, sp, h, d in group:
        off = len(words)
        words += w
        spaces += sp[:-1] + [True]
        heads += [None if x is None else x + off for x in h]
        deps += d
        starts += [True] + [False] * (len(w) - 1)
    spaces[-1] = False
    return Doc(vocab, words=words, spaces=spaces, heads=heads, deps=deps, sent_starts=starts)


GROUP_SIZE = 1  # grouping partial trees let arcs cross sentence boundaries: LAS -3, sentence F -8 (docs/06-phase-2.md)


def select(sp_path: Path, st_path: Path, out: Path, min_agree: float, with_upos: bool = False,
           group_size: int = GROUP_SIZE) -> None:
    st = {}
    for l in open(st_path, encoding="utf8"):
        r = json.loads(l)
        st[r["id"]] = r
    vocab = spacy.blank("id").vocab
    db = DocBin(store_user_data=False)
    group = []
    total = kept = with_pos = 0
    agree_hist = []
    for l in open(sp_path, encoding="utf8"):
        a = json.loads(l)
        b = st.get(a["id"])
        if b is None or len(b["heads"]) != len(a["heads"]):
            continue
        total += 1
        n = len(a["heads"])
        same = [a["heads"][i] == b["heads"][i] and a["deps"][i] == b["deps"][i] for i in range(n)]
        share = sum(same) / n
        agree_hist.append(share)
        roots = sum(h == 0 for h in a["heads"])
        if share < min_agree or roots != 1 or a.get("n_sents", 1) != 1:
            continue
        kept += 1
        # agreed arcs only; tokens where the parsers disagree get a missing head/label
        heads = [(i if h == 0 else h - 1) if same[i] else None for i, h in enumerate(a["heads"])]
        deps = [("ROOT" if d == "root" else d) if same[i] else None for i, d in enumerate(a["deps"])]
        if a["upos"] == b["upos"]:
            with_pos += 1  # reported only; POS without features would teach the morphologizer to drop them
        group.append((a["words"], a["spaces"], heads, deps))
        if len(group) == group_size:
            db.add(group_doc(vocab, group))
            group = []
    if group:
        db.add(group_doc(vocab, group))
    db.to_disk(out)
    full = sum(s == 1.0 for s in agree_hist)
    for th in (1.0, 0.95, 0.9, 0.85, 0.8):
        print(f"  agreement >= {th}: {sum(x >= th for x in agree_hist)} sentences")
    print(f"{total} sentences compared; mean arc agreement {sum(agree_hist) / max(total, 1):.3f}; "
          f"full-tree agreement {full} ({full / max(total, 1):.1%}); written {len(db)} "
          f"({with_pos} with agreed UPOS) -> {out}")
    print(f"  {kept} sentences grouped into {len(db)} pseudo-documents of {group_size}")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd")
    ap.add_argument("args", nargs="+")
    ap.add_argument("--max", type=int)
    ap.add_argument("--min-agree", type=float, default=1.0)
    a = ap.parse_args()
    if a.cmd == "prepare":
        prepare(a.args[0], Path(a.args[1]), a.max)
    elif a.cmd == "spacy-parse":
        spacy_parse(a.args[0], Path(a.args[1]), Path(a.args[2]))
    elif a.cmd == "select":
        select(Path(a.args[0]), Path(a.args[1]), Path(a.args[2]), a.min_agree)

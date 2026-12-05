"""Frequency truecaser for lowercased Indonesian text (NERP, POSP).

Usage:
  python scripts/truecase.py build MODEL_JSON            # count casings in cased training text
  python scripts/truecase.py eval MODEL_JSON             # casing accuracy on lowercased dev splits
  python scripts/truecase.py apply MODEL_JSON IN.spacy OUT.spacy

Counts come only from converted *training* files (already deduplicated against
every frozen test set): UD train, NERGRIT/NER UI/NER UGM train, SINGGALANG.
For each lowercased form the most frequent casing seen in non-sentence-initial
position wins; bigram counts (previous word + form) break ties where they are
reliable. Sentence-initial tokens are capitalised. Unknown words stay lowercase.
"""

from __future__ import annotations

import collections
import json
import sys
from pathlib import Path

import spacy
from spacy.tokens import Doc, DocBin

ROOT = Path(__file__).resolve().parent.parent
TRAIN_FILES = ["corpus/ud/train.spacy", "corpus/ner/nergrit-train.spacy", "corpus/ner/nerui-train.spacy",
               "corpus/ner/nerugm-train.spacy", "corpus/ner/singgalang-train.spacy"]
DEV_FILES = ["corpus/ner/nergrit-dev.spacy", "corpus/ner/nerui-dev.spacy", "corpus/ner/nerugm-dev.spacy",
             "corpus/ud/gsd-dev.spacy"]


def sentences(path: Path, vocab):
    for doc in DocBin().from_disk(path).get_docs(vocab):
        if doc.has_annotation("SENT_START"):
            for s in doc.sents:
                yield [t.text for t in s]
        else:
            yield [t.text for t in doc]


class Truecaser:
    def __init__(self, uni=None, bi=None):
        self.uni = uni or {}
        self.bi = bi or {}

    @classmethod
    def build(cls, vocab) -> "Truecaser":
        uni = collections.defaultdict(collections.Counter)
        bi = collections.defaultdict(collections.Counter)
        for f in TRAIN_FILES:
            for sent in sentences(ROOT / f, vocab):
                for i, w in enumerate(sent):
                    if i == 0 or not w[:1].isalpha():
                        continue
                    uni[w.lower()][w] += 1
                    bi[f"{sent[i - 1].lower()} {w.lower()}"][w] += 1
        uni_best = {k: c.most_common(1)[0][0] for k, c in uni.items() if c.most_common(1)[0][0] != k}
        bi_best = {}
        for k, c in bi.items():
            top, n = c.most_common(1)[0]
            form = k.split(" ", 1)[1]
            if n >= 3 and n / sum(c.values()) >= 0.9 and top != uni_best.get(form, form):
                bi_best[k] = top
        return cls(uni_best, bi_best)

    def case(self, words: list[str]) -> list[str]:
        out = []
        for i, w in enumerate(words):
            lw = w.lower()
            prev = words[i - 1].lower() if i else ""
            c = self.bi.get(f"{prev} {lw}") or self.uni.get(lw) or lw
            if i == 0 or (i > 0 and words[i - 1] in {".", "!", "?"}) or (i > 0 and words[i - 1] == '"' and i == 1):
                c = c[:1].upper() + c[1:]
            out.append(c)
        return out

    def save(self, path: Path):
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps({"uni": self.uni, "bi": self.bi}, ensure_ascii=False))

    @classmethod
    def load(cls, path: Path) -> "Truecaser":
        d = json.loads(path.read_text())
        return cls(d["uni"], d["bi"])


def main(argv):
    nlp = spacy.blank("id")
    cmd, model = argv[0], Path(argv[1])
    if cmd == "build":
        tc = Truecaser.build(nlp.vocab)
        tc.save(model)
        print(f"{len(tc.uni)} unigram and {len(tc.bi)} bigram casing rules -> {model}")
    elif cmd == "eval":
        tc = Truecaser.load(model)
        for f in DEV_FILES:
            tok = ok = cap = cap_ok = 0
            for sent in sentences(ROOT / f, nlp.vocab):
                pred = tc.case([w.lower() for w in sent])
                for g, p in zip(sent, pred):
                    if not g[:1].isalpha():
                        continue
                    tok += 1
                    ok += g == p
                    if g[:1].isupper():
                        cap += 1
                        cap_ok += p[:1].isupper()
            print(f"{Path(f).stem:14} token casing acc {ok / tok:.3f}   recall of capitalised words {cap_ok / cap:.3f}")
    elif cmd == "apply":
        tc = Truecaser.load(model)
        db = DocBin()
        for doc in DocBin().from_disk(argv[2]).get_docs(nlp.vocab):
            words = tc.case([t.text for t in doc])
            new = Doc(nlp.vocab, words=words, spaces=[bool(t.whitespace_) for t in doc])
            ents = [new.char_span(e.start_char, e.end_char, label=e.label_) for e in doc.ents]
            missing = [new[t.i:t.i + 1] for t in doc if t.ent_iob == 0]
            new.set_ents(ents, missing=missing, default="outside")
            db.add(new)
        db.to_disk(argv[3])
        print(f"Truecased {len(db)} docs -> {argv[3]}")


if __name__ == "__main__":
    main(sys.argv[1:])

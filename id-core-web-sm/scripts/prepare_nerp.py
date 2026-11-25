"""Make NERP usable for training: truecase it and neutralise its missing ORG labels.

Usage: python scripts/prepare_nerp.py TRUECASER_JSON NER_MODEL IN.spacy OUT.spacy

NERP is lowercased (fixed by scripts/truecase.py) and has no ORG label:
government bodies and parties (kpk, dpr, golkar) are tagged O, which would
teach a model that organisations are not entities. A cased NER model is run
over the truecased text; every ORG span it predicts that does not overlap a
NERP entity is set to *missing*, so training neither confirms nor denies it.
"""

from __future__ import annotations

import sys
from pathlib import Path

import spacy
from spacy.tokens import Doc, DocBin

sys.path.insert(0, str(Path(__file__).parent))
from truecase import Truecaser  # noqa: E402


def main(tc_path: str, model: str, src: str, out: str) -> None:
    tc = Truecaser.load(Path(tc_path))
    ner = spacy.load(model)
    vocab = spacy.blank("id").vocab
    db, neutralised = DocBin(), 0
    for doc in DocBin().from_disk(src).get_docs(vocab):
        words = tc.case([t.text for t in doc])
        new = Doc(vocab, words=words, spaces=[bool(t.whitespace_) for t in doc])
        ents = [new.char_span(e.start_char, e.end_char, label=e.label_) for e in doc.ents]
        missing = [new[t.i:t.i + 1] for t in doc if t.ent_iob == 0]
        taken = {i for e in ents for i in range(e.start, e.end)} | {s.start for s in missing}
        for p in ner(new.text).ents:
            if p.label_ != "ORG":
                continue
            span = new.char_span(p.start_char, p.end_char, alignment_mode="expand")
            if span is not None and not taken.intersection(range(span.start, span.end)):
                missing.append(span)
                neutralised += 1
        new.set_ents(ents, missing=missing, default="outside")
        db.add(new)
    db.to_disk(out)
    print(f"{src}: {len(db)} docs truecased, {neutralised} predicted ORG spans set to missing -> {out}")


if __name__ == "__main__":
    main(*sys.argv[1:5])

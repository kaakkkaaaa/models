"""Sentence segmentation with and without a standalone senter in front of the parser.

Usage: python scripts/eval_senter.py UD_MODEL SENTER_MODEL OUT_JSON TEST.spacy [TEST.spacy ...]

For each test file, scores the UD pipeline twice on raw text: as it is (the
parser sets sentence boundaries) and with SENTER_MODEL's senter placed before
the parser (the parser keeps preset boundaries). Reports sents_p/r/f and LAS,
since segmentation also changes the parse.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import spacy
from spacy.tokens import DocBin
from spacy.training import Example

sys.path.insert(0, str(Path(__file__).parent))
import id_lemma  # noqa: E402,F401
import id_rules  # noqa: E402,F401
import id_tokenizer  # noqa: E402,F401


def with_senter(ud: str, senter: str):
    nlp = spacy.load(ud)
    if "senter" in nlp.component_names:
        nlp.enable_pipe("senter")
        nlp.remove_pipe("senter")
    sen = spacy.load(senter)
    sen.replace_listeners("tok2vec", "senter", ["model.tok2vec"])
    nlp.add_pipe("senter", source=sen, before="parser")
    return nlp


def main(ud: str, senter: str, out: str, *tests: str) -> None:
    res = {}
    for name, nlp in [("parser", spacy.load(ud)), ("senter", with_senter(ud, senter))]:
        for t in tests:
            refs = list(DocBin().from_disk(t).get_docs(nlp.vocab))
            s = nlp.evaluate([Example(nlp.make_doc(r.text), r) for r in refs])
            res.setdefault(Path(t).stem, {})[name] = {k: s.get(k) for k in ("sents_p", "sents_r", "sents_f", "dep_las")}
            print(f"{Path(t).stem:22} {name:7} sents F {100 * s['sents_f']:.2f}  LAS {100 * s['dep_las']:.2f}")
    Path(out).parent.mkdir(parents=True, exist_ok=True)
    Path(out).write_text(json.dumps(res, indent=2))


if __name__ == "__main__":
    main(*sys.argv[1:])

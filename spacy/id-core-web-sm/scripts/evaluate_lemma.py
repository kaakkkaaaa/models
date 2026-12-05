"""Lemma accuracy, case-sensitive and case-insensitive, overall and on words
unseen in UD training.

Usage: python scripts/evaluate_lemma.py MODEL OUT_JSON TEST.spacy [TEST.spacy ...]
       [--fallback LEMMA_DATA.json] [--no-fallback]

Raw text, the pipeline's own tokenizer, gold-aligned tokens only (spaCy's
scorer does the same). --fallback adds id_lemma_fallback with that data after
the trainable lemmatizer; --no-fallback removes it if the pipeline has it.
The "unseen" split uses the fallback data's seen forms.

Case-insensitive accuracy is the convention-free measure of lemmatization:
UD Indonesian-GSD lowercases every lemma, CSUI keeps the form's case
(docs/09-lemmatizer.md).
"""

from __future__ import annotations

import argparse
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


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("model")
    ap.add_argument("out", type=Path)
    ap.add_argument("tests", nargs="+")
    ap.add_argument("--fallback")
    ap.add_argument("--no-fallback", action="store_true")
    a = ap.parse_args()
    nlp = spacy.load(a.model)
    if a.no_fallback and "id_lemma_fallback" in nlp.pipe_names:
        nlp.remove_pipe("id_lemma_fallback")
    if a.fallback and "id_lemma_fallback" not in nlp.pipe_names:
        fb = nlp.add_pipe("id_lemma_fallback", after="trainable_lemmatizer")
        fb.initialize(data_path=a.fallback)
    seen = set()
    if a.fallback:
        seen = set(json.loads(Path(a.fallback).read_text(encoding="utf8"))["seen"])
    elif "id_lemma_fallback" in nlp.pipe_names:
        seen = nlp.get_pipe("id_lemma_fallback").seen
    results = {}
    for test in a.tests:
        c = {k: 0 for k in ("n", "cs", "ci", "n_unseen", "cs_unseen", "ci_unseen")}
        for gold in DocBin().from_disk(test).get_docs(nlp.vocab):
            pred = nlp(gold.text)
            ex = Example(pred, gold)
            for t in pred:
                al = ex.alignment.x2y[t.i]
                if len(al) != 1:
                    continue
                g = gold[int(al[0])]
                if g.text != t.text or not g.lemma_:
                    continue
                unseen = t.text.lower() not in seen if seen else False
                for suffix, use in (("", True), ("_unseen", unseen)):
                    if use:
                        c["n" + suffix] += 1
                        c["cs" + suffix] += t.lemma_ == g.lemma_
                        c["ci" + suffix] += t.lemma_.lower() == g.lemma_.lower()
        r = {"lemma_acc": c["cs"] / c["n"], "lemma_acc_ci": c["ci"] / c["n"], "tokens": c["n"]}
        if c["n_unseen"]:
            r.update({"unseen_share": c["n_unseen"] / c["n"], "lemma_acc_unseen": c["cs_unseen"] / c["n_unseen"],
                      "lemma_acc_ci_unseen": c["ci_unseen"] / c["n_unseen"]})
        results[Path(test).stem] = r
        msg = f"{Path(test).stem:12} lemma {100 * r['lemma_acc']:.2f}  case-insensitive {100 * r['lemma_acc_ci']:.2f}"
        if c["n_unseen"]:
            msg += (f"  | unseen {100 * r['unseen_share']:.1f}% of tokens: {100 * r['lemma_acc_unseen']:.2f} / "
                    f"ci {100 * r['lemma_acc_ci_unseen']:.2f}")
        print(msg)
    if "id_lemma_fallback" in nlp.pipe_names:
        results["fallback_counts"] = nlp.get_pipe("id_lemma_fallback").counts
        print("fallback:", results["fallback_counts"])
    a.out.parent.mkdir(parents=True, exist_ok=True)
    a.out.write_text(json.dumps(results, indent=2))


if __name__ == "__main__":
    main()

"""Evaluate an NER pipeline on test sets with a different (coarser) label schema.

Usage: python scripts/evaluate_ner.py MODEL OUT_JSON TEST.spacy [TEST.spacy ...]
       [--collapse GPE=PLACE,LOC=PLACE,FAC=PLACE] [--keep PERSON,ORG,PLACE] [--rules]
       [--rules-conventions v0.1|v0.2]

Predicted labels are mapped with --collapse, then predictions outside --keep
are dropped (the test sets do not annotate them). --rules appends the
id_rule_ner component. --rules-conventions rebuilds the pipeline's id_rule_ner
with that span convention (scripts/id_rules.py). Gold tokens marked missing are ignored by spaCy's
scorer as usual. Load custom code by importing scripts/id_tokenizer.py and
scripts/id_rules.py (done here).
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import spacy
from spacy.language import Language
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
    ap.add_argument("--collapse", default="")
    ap.add_argument("--keep", default="")
    ap.add_argument("--rules", action="store_true")
    ap.add_argument("--rules-conventions", choices=["v0.1", "v0.2"])
    a = ap.parse_args()
    collapse = dict(kv.split("=") for kv in a.collapse.split(",") if kv)
    keep = set(a.keep.split(",")) if a.keep else None

    nlp = spacy.load(a.model)
    if a.rules:
        nlp.add_pipe("id_rule_ner", last=True)
    if a.rules_conventions:
        nlp.replace_pipe("id_rule_ner", "id_rule_ner", config={"conventions": a.rules_conventions})

    @Language.component("map_labels")
    def map_labels(doc):
        ents = []
        for e in doc.ents:
            lab = collapse.get(e.label_, e.label_)
            if keep is None or lab in keep:
                ents.append(doc.char_span(e.start_char, e.end_char, label=lab))
        doc.ents = [e for e in ents if e is not None]
        return doc

    nlp.add_pipe("map_labels", last=True)
    results = {}
    for t in a.tests:
        refs = list(DocBin().from_disk(t).get_docs(nlp.vocab))
        examples = [Example(nlp.make_doc(r.text), r) for r in refs]
        scores = nlp.evaluate(examples)
        res = {k: scores.get(k) for k in ("ents_p", "ents_r", "ents_f")}
        res["ents_per_type"] = scores.get("ents_per_type")
        results[Path(t).stem] = res
        print(f"{Path(t).stem:28} P {100 * res['ents_p']:.2f}  R {100 * res['ents_r']:.2f}  F {100 * res['ents_f']:.2f}")
    a.out.parent.mkdir(parents=True, exist_ok=True)
    a.out.write_text(json.dumps(results, indent=2))


if __name__ == "__main__":
    main()

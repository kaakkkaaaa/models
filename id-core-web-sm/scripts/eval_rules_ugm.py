"""Overlap check of the rule entities against NER UGM's TIME and QUANTITY spans.

Usage: python scripts/eval_rules_ugm.py ASSETS_NER_DIR LEXICON_JSON OUT_JSON [--split train,dev]

NER UGM draws boundaries differently from OntoNotes ("12 kota" vs CARDINAL
"12"), so this counts *overlap*, not exact matches:
  recall    = share of UGM spans overlapped by a rule span of a compatible label
  precision = share of rule spans (of those labels) that overlap a UGM span
UGM annotators did not mark every date (e.g. relative ones), so precision is a
lower bound. Uses train/dev only; the frozen test split is not read.
"""

from __future__ import annotations

import collections
import json
import sys
from pathlib import Path

import spacy

sys.path.insert(0, str(Path(__file__).parent))
import id_rules  # noqa: E402,F401
from common import guess_spaces, read_column_file, tags_to_spans  # noqa: E402
from id_tokenizer import IndonesianUDTokenizer  # noqa: E402

COMPATIBLE = {"TIME": {"DATE", "TIME"}, "QUANTITY": {"CARDINAL", "QUANTITY", "PERCENT", "MONEY"}}


def main(src: Path, lexicon: str, out: Path, splits: list[str]) -> None:
    nlp = spacy.blank("id")
    nlp.tokenizer = IndonesianUDTokenizer(nlp)
    nlp.tokenizer.initialize(lexicon_path=lexicon)
    nlp.add_pipe("id_rule_ner")
    hit, total = collections.Counter(), collections.Counter()
    rp_hit, rp_total = collections.Counter(), collections.Counter()
    misses = collections.defaultdict(collections.Counter)
    extras = collections.Counter()
    for split in splits:
        for s in read_column_file(src / "nerugm" / f"{split}.tsv"):
            spaces = guess_spaces(s.tokens)
            text, offs, pos = "", [], 0
            for t, sp in zip(s.tokens, spaces):
                offs.append((len(text), len(text) + len(t)))
                text += t + (" " if sp else "")
            gold = [(offs[a][0], offs[b - 1][1], lab) for a, b, lab in tags_to_spans(s.tags, "BIO") if lab in COMPATIBLE]
            doc = nlp(text)
            pred = [(e.start_char, e.end_char, e.label_) for e in doc.ents]
            for gs, ge, gl in gold:
                total[gl] += 1
                if any(ps < ge and gs < pe and pl in COMPATIBLE[gl] for ps, pe, pl in pred):
                    hit[gl] += 1
                else:
                    misses[gl][text[gs:ge]] += 1
            for ps, pe, pl in pred:
                for gl, labs in COMPATIBLE.items():
                    if pl in labs:
                        rp_total[gl] += 1
                        if any(ps < ge and gs < pe and g == gl for gs, ge, g in gold):
                            rp_hit[gl] += 1
                        elif gl == "TIME":
                            extras[f"{pl}: {text[ps:pe]}"] += 1
    res = {}
    for gl in COMPATIBLE:
        res[gl] = {"gold_spans": total[gl], "recall_overlap": round(hit[gl] / max(total[gl], 1), 3),
                   "rule_spans": rp_total[gl], "precision_overlap": round(rp_hit[gl] / max(rp_total[gl], 1), 3),
                   "top_misses": misses[gl].most_common(25)}
        print(f"{gl}: recall {res[gl]['recall_overlap']:.3f} ({hit[gl]}/{total[gl]}), "
              f"precision>= {res[gl]['precision_overlap']:.3f} ({rp_hit[gl]}/{rp_total[gl]})")
    res["date_time_spans_not_in_ugm"] = extras.most_common(30)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(res, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    import argparse

    ap = argparse.ArgumentParser()
    ap.add_argument("src", type=Path)
    ap.add_argument("lexicon")
    ap.add_argument("out", type=Path)
    ap.add_argument("--split", default="train,dev")
    a = ap.parse_args()
    main(a.src, a.lexicon, a.out, a.split.split(","))

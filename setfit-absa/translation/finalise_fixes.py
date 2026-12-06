"""Final rules on top of fix_passes.py output (no model calls).

Ordinal rule for spans that occur more than once in `text`:
- if the English aspect occurs as many times in `text_en` as the span does in `text`, mentions line up
  one to one, so ordinal = ordinal_en;
- otherwise keep the occurrence the model picked (fix_passes.py), or the English ordinal clipped to
  the available occurrences when it gave no usable answer.
Plus hand-checked decisions on the rows recovered by fix_passes.py.

Usage: python finalise_fixes.py FIXED_DIR NAME
"""

import json
import os
import sys

import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fix_passes import occurrences  # noqa: E402
from translate_absa import nth_find  # noqa: E402

# (span_en, recovered span) -> new span, or None to drop the row again
MANUAL = {
    ("glasses of wine", "*tiga* gelas anggur"): "gelas anggur",
    ("performance", "Kinerjanya"): "performanya",
    ("bill", "harapan"): None,          # translation dropped "bill"
    ("Touchpad", "touchpad"): None,     # translation dropped half the sentence
}

base, name = sys.argv[1], sys.argv[2]
d = os.path.join(base, f"fixed-{name}")
changes = [json.loads(l) for l in open(os.path.join(d, "changes.jsonl"))]
recovered = {(c["split"], c["text_en"], c["span_en"]) for c in changes if c["pass"] == "B-recovered"}
review = [json.loads(l) for l in open(os.path.join(d, "review.jsonl"))]
review = [r for r in review if not r["reason"].startswith("span occurs more than once")]
how_by_row = {}
for c in changes:
    if c["pass"] == "A-ordinal":
        how_by_row[(c["split"], c["text_en"], c["span_en"], c["new"])] = c["how"]
log = []

for split in ["train", "test"]:
    fn = os.path.join(d, "data", f"{split}-00000-of-00001.parquet")
    df = pd.read_parquet(fn)
    keep = []
    for i, r in df.iterrows():
        k = (split, r.text_en, r.span_en)
        if k in recovered and (r.span_en, r.span) in MANUAL:
            new = MANUAL[(r.span_en, r.span)]
            if new is None:
                keep.append(False)
                review.append({"split": split, "text_en": r.text_en, "span_en": r.span_en, "label": r.label,
                               "text": r.text, "reason": "no aligned span (translation dropped or changed the aspect; manual check)"})
                log.append(("dropped", r.span_en, r.span))
                continue
            df.at[i, "span"] = new
            df.at[i, "ordinal"] = 0 if len(occurrences(r.text, new)) == 1 else min(int(r.ordinal_en), len(occurrences(r.text, new)) - 1)
            log.append(("manual", r.span_en, f"{r.span} -> {new}"))
        keep.append(True)
    df = df[keep].reset_index(drop=True)

    for i, r in df.iterrows():
        n_id = len(occurrences(r.text, r.span))
        if n_id < 2:
            continue
        n_en = len(occurrences(r.text_en, r.span_en))
        if n_en == n_id and int(r.ordinal_en) < n_id:
            new, how = int(r.ordinal_en), "English ordinal (same number of mentions)"
        elif int(r.ordinal) < n_id and how_by_row.get((split, r.text_en, r.span_en, int(r.ordinal)), "occurrence check") == "occurrence check":
            new, how = int(r.ordinal), "occurrence check by the model"
        else:
            new, how = min(int(r.ordinal_en), n_id - 1), "English ordinal (clipped)"
        if new != int(r.ordinal):
            log.append(("ordinal", r.span_en, f"{r.ordinal} -> {new} ({how})"))
        df.at[i, "ordinal"] = new
        review.append({"split": split, "text_en": r.text_en, "span_en": r.span_en, "label": r.label,
                       "text": r.text, "span": r.span, "ordinal": new,
                       "reason": f"span occurs more than once; ordinal by {how} (row kept)"})
    bad = sum(nth_find(t, s, int(o)) < 0 for t, s, o in zip(df.text, df.span, df.ordinal))
    assert bad == 0
    df.to_parquet(fn, index=False)
    print(name, split, len(df))

with open(os.path.join(d, "review.jsonl"), "w") as fh:
    for r in review:
        fh.write(json.dumps(r, ensure_ascii=False, default=str) + "\n")
for x in log:
    if x[0] != "ordinal":
        print("  ", *x)
print("  ordinals changed by the final rule:", sum(x[0] == "ordinal" for x in log))

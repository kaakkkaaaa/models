"""Summarize the result.json files under a run folder as a Markdown table.

Each row is one body x task x shots, with the mean and standard deviation over its runs (seeds, or IndoLEM folds)
of the test scores. F1 is each benchmark's own metric: macro F1 for SmSA and EmoT, binary F1 of the positive class
for IndoLEM. The last column is the paper's fine-tuned IndoBERT-base score on the full training set.

Usage: python summarize.py runs [--split dev]
"""
import argparse
import glob
import json
import os
import statistics
import sys
from collections import defaultdict

# Fine-tuned IndoBERT-base on the full training data, test F1 x 100.
#   SmSA, EmoT: IndoNLU (Wilie et al. 2020), Table 5, row IndoBERT_BASE (phase one), macro F1.
#   IndoLEM sentiment: Koto et al. 2020, Table 5, row IndoBERT, F1 averaged over 5 folds.
PAPER = {"smsa": 87.73, "emot": 75.48, "indolem": 84.13}
TASKS = ["smsa", "emot", "indolem"]
NAMES = {"smsa": "SmSA", "emot": "EmoT", "indolem": "IndoLEM sentiment"}
BODIES = {"firqaaa/indo-sentence-bert-base": "indo-sentence-bert-base",
          "indobenchmark/indobert-base-p1": "indobert-base-p1 (baseline)"}


def fmt(values):
    values = [100 * v for v in values]
    if len(values) == 1:
        return f"{values[0]:.1f}"
    return f"{statistics.mean(values):.1f} ± {statistics.stdev(values):.1f}"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("root")
    ap.add_argument("--split", default="test", choices=["dev", "test"])
    a = ap.parse_args()

    groups = defaultdict(list)
    for path in glob.glob(os.path.join(a.root, "**", "result.json"), recursive=True):
        with open(path) as f:
            r = json.load(f)
        groups[(r["base"], r["task"], r["shots"])].append(r)
    if not groups:
        raise SystemExit(f"no result.json under {a.root}")

    def order(key):
        base, task, shots = key
        return (TASKS.index(task), shots, list(BODIES).index(base) if base in BODIES else 99, base)

    print(f"| Task | Shots per class | Body | Runs | F1 | Macro F1 | Accuracy | Paper (full data) |")
    print("|---|---:|---|---:|---:|---:|---:|---:|")
    for key in sorted(groups, key=order):
        base, task, shots = key
        runs = groups[key]
        if len({json.dumps(r["settings"], sort_keys=True) for r in runs}) > 1:
            print(f"warning: {task} {shots}-shot {base}: runs with different settings are averaged together",
                  file=sys.stderr)
        s = [r[a.split] for r in runs]
        print(f"| {NAMES[task]} | {shots} | {BODIES.get(base, base)} | {len(runs)} "
              f"| {fmt([x['f1_paper'] for x in s])} | {fmt([x['macro_f1'] for x in s])} "
              f"| {fmt([x['accuracy'] for x in s])} | {PAPER[task]:.2f} |")
    print(f"\nScores x 100 on the {a.split} split; mean ± standard deviation over runs.")


if __name__ == "__main__":
    main()

"""Load the Indonesian benchmark tasks used by train_setfit.py, from the benchmarks' GitHub repos at pinned commits.

  smsa     IndoNLU SmSA: document sentiment, 3 classes (positive, negative, neutral); 11,000 / 1,260 / 500
  emot     IndoNLU EmoT: tweet emotion, 5 classes (anger, fear, happy, love, sadness); 3,521 / 440 / 440
           (the IndoNLU paper says 442 test rows; the released file has 440)
  indolem  IndoLEM sentiment: tweets and hotel reviews, 2 classes (0 negative, 1 positive), 5 folds of
           3,638-3,645 / 399 / 1,004-1,011

Nothing is stored locally: each call downloads the files again.

Usage, to check the data: python data.py [smsa|emot|indolem ...] [--fold N]
"""
import argparse
import csv
import io
import urllib.request
from collections import Counter

TASKS = ["smsa", "emot", "indolem"]
INDONLU = "https://raw.githubusercontent.com/IndoNLP/indonlu/ce728f6926a36174b9923dfe49d6a6839b6e9bb7/dataset"
INDOLEM = "https://raw.githubusercontent.com/indolem/indolem/777fdc680cfa85243f08e60045e3d34ca49756ed/sentiment/data"
SIZES = {  # rows per split, from the IndoNLU paper (Table 1)
    "smsa": {"train": 11000, "dev": 1260, "test": 500},
    "emot": {"train": 3521, "dev": 440, "test": 440},  # the paper says 442; the released file has 440
}


def fetch(url):
    with urllib.request.urlopen(url) as r:
        return r.read().decode("utf-8")


def load_task(task, fold):
    """Return {"train", "dev", "test"} lists of (text, label) with string labels."""
    splits = {}
    if task == "smsa":
        # TSV without a header: text <tab> label. Texts contain quote characters, so no quoting.
        for name, file in [("train", "train_preprocess"), ("dev", "valid_preprocess"), ("test", "test_preprocess")]:
            rows = csv.reader(io.StringIO(fetch(f"{INDONLU}/smsa_doc-sentiment-prosa/{file}.tsv")),
                              delimiter="\t", quoting=csv.QUOTE_NONE)
            splits[name] = [(r[0], r[1]) for r in rows if r]
    elif task == "emot":
        # CSV with a header: label,tweet
        for name, file in [("train", "train_preprocess"), ("dev", "valid_preprocess"), ("test", "test_preprocess")]:
            rows = list(csv.reader(io.StringIO(fetch(f"{INDONLU}/emot_emotion-twitter/{file}.csv"))))
            assert rows[0] == ["label", "tweet"], rows[0]
            splits[name] = [(r[1], r[0]) for r in rows[1:]]
    elif task == "indolem":
        # CSV with a header: sentence,sentiment; 0 = negative, 1 = positive
        names = {"0": "negative", "1": "positive"}
        for name in ["train", "dev", "test"]:
            rows = list(csv.reader(io.StringIO(fetch(f"{INDOLEM}/{name}{fold}.csv"))))
            assert rows[0] == ["sentence", "sentiment"], rows[0]
            splits[name] = [(r[0], names[r[1]]) for r in rows[1:]]
    else:
        raise ValueError(task)
    if task in SIZES:
        for name, n in SIZES[task].items():
            assert len(splits[name]) == n, f"{task} {name}: {len(splits[name])} rows, expected {n}"
    return splits


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("tasks", nargs="*", default=TASKS, choices=TASKS)
    ap.add_argument("--fold", type=int, default=None, help="IndoLEM fold 0-4; default all five")
    a = ap.parse_args()
    for task in a.tasks:
        folds = ([a.fold] if a.fold is not None else range(5)) if task == "indolem" else [None]
        for fold in folds:
            splits = load_task(task, fold)
            name = task if fold is None else f"{task} fold {fold}"
            for split, rows in splits.items():
                counts = Counter(y for _, y in rows)
                print(f"{name:15} {split:5} {len(rows):6,}  " + ", ".join(f"{k} {v:,}" for k, v in sorted(counts.items())))


if __name__ == "__main__":
    main()

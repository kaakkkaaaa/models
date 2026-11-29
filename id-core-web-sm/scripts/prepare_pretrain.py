"""Raw text for `spacy pretrain`: one paragraph per JSONL line ({"text": ...}).

Usage:
  python scripts/prepare_pretrain.py wikipedia OUT.jsonl PARQUET [PARQUET ...] [--max-words N] [--seed 0]
  python scripts/prepare_pretrain.py casing OUT.json WIKIPEDIA.jsonl [--holdout 20000]
      Casing table for truecasing: for each lowercased word, its most frequent
      casing in non-sentence-initial position in the cased Wikipedia text.
      Paragraphs after the first --holdout are counted; the first --holdout
      are lowercased, truecased and scored (word accuracy; recall and
      precision of capitalised words).
  python scripts/prepare_pretrain.py indo4b OUT.jsonl ARCHIVE.tar.xz CASING.json [--seed 0]
      Samples Indo4B (lowercased) by source (INDO4B_SAMPLE), in runs of
      10 consecutive lines joined into one paragraph, truecases it with
      CASING.json, and applies the same duplicate and frozen-test filters.
      The Wikipedia files are skipped (the cased dump is used instead), and so
      is JW300 (withdrawn from distribution over copyright).
  python scripts/prepare_pretrain.py mix OUT.jsonl IN.jsonl [IN.jsonl ...] [--seed 0]
      Concatenates the files' lines in the order given and shuffles them with
      random.Random(seed). Variant B's text is `mix` of the Wikipedia and the
      truecased Indo4B files, in that order, with seed 0.

Paragraphs are kept when they look like running prose:
- at least 12 words;
- they end in sentence punctuation;
- at least 70% of their characters are letters or spaces.

Then three filters apply:
- **Bot-written stubs.** Indonesian Wikipedia has hundreds of thousands of
  near-identical stubs ("X adalah spesies spons yang tergolong dalam kelas
  Y..."). Each paragraph gets a skeleton in which capitalised words and digits
  are blanked out, and at most 20 paragraphs per skeleton are kept.
- **Duplicates.** Exact duplicate paragraphs are dropped.
- **Frozen test sentences.** A paragraph is dropped if any of its sentences
  (a rough split at . ! ?) matches a frozen test sentence by
  common.sentence_key. This is the same check the training data gets.

The kept paragraphs are shuffled and cut at --max-words.
"""

from __future__ import annotations

import argparse
import collections
import json
import random
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from common import sentence_key  # noqa: E402
from frozen import frozen_keys  # noqa: E402

SENT_SPLIT = re.compile(r"(?<=[.!?])\s+(?=[\"'“(]?[A-Z0-9])")
SKELETON_CAP = 20


def skeleton(p: str) -> str:
    words = [("C" if w[:1].isupper() else "0" if w[:1].isdigit() else w.lower()) for w in p.split()]
    return " ".join(words[:25])


def prose(p: str) -> bool:
    if len(p.split()) < 12 or p[-1:] not in ".!?\"”'":
        return False
    good = sum(c.isalpha() or c.isspace() for c in p)
    return good / len(p) >= 0.7


def wikipedia(a) -> None:
    import pyarrow.parquet as pq

    frozen = frozen_keys()
    seen, skel = set(), collections.Counter()
    stats = collections.Counter()
    kept = []
    for f in a.inputs:
        for batch in pq.ParquetFile(f).iter_batches(columns=["text"], batch_size=2000):
            for text in batch.column(0).to_pylist():
                for p in text.split("\n"):
                    p = " ".join(p.split())
                    if not p:
                        continue
                    stats["paragraphs"] += 1
                    if not prose(p):
                        stats["not prose"] += 1
                        continue
                    h = hash(p)
                    if h in seen:
                        stats["duplicate"] += 1
                        continue
                    seen.add(h)
                    s = skeleton(p)
                    skel[s] += 1
                    if skel[s] > SKELETON_CAP:
                        stats["template"] += 1
                        continue
                    if any(sentence_key(x) in frozen for x in SENT_SPLIT.split(p)):
                        stats["frozen test sentence"] += 1
                        continue
                    kept.append(p)
        print(f"{f}: {len(kept):,} paragraphs kept so far", flush=True)
    random.Random(a.seed).shuffle(kept)
    words = 0
    out = Path(a.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    with open(out, "w", encoding="utf8") as fh:
        for p in kept:
            n = len(p.split())
            if a.max_words and words + n > a.max_words:
                break
            fh.write(json.dumps({"text": p}, ensure_ascii=False) + "\n")
            words += n
            stats["written"] += 1
    stats["words written"] = words
    for k, v in stats.items():
        print(f"  {k:22} {v:,}")


WORD = re.compile(r"^([\"'“‘(\[]*)(.*?)([\"'”’)\],.;:!?]*)$")
# Fraction of 10-line blocks kept per Indo4B file (about 105M words in total).
INDO4B_SAMPLE = {
    "kompas.txt": 1.0, "tempo.txt": 1.0, "bppt.txt": 1.0, "talpco_indonesia.txt": 1.0,
    "frog_storytelling.txt": 1.0, "parallel_corpus.txt": 1.0,
    "opensubtitles.txt": 0.17, "oscar_all_uncased.txt": 0.021, "conllu_all_uncased.txt": 0.025,
}
BLOCK = 10


def build_casing(paragraphs) -> dict[str, str]:
    counts: dict[str, collections.Counter] = collections.defaultdict(collections.Counter)
    for p in paragraphs:
        for sent in SENT_SPLIT.split(p):
            for w in sent.split()[1:]:
                core = WORD.match(w).group(2)
                if core.isalpha() or "-" in core:
                    counts[core.lower()][core] += 1
    return {k: c.most_common(1)[0][0] for k, c in counts.items() if c.most_common(1)[0][0] != k}


def truecase(text: str, casing: dict[str, str]) -> str:
    out = []
    start = True
    for w in text.split():
        pre, core, post = WORD.match(w).groups()
        cased = casing.get(core, core)
        if start and cased[:1].islower():
            cased = cased[:1].upper() + cased[1:]
        out.append(pre + cased + post)
        start = post[-1:] in ".!?" if post else False
    return " ".join(out)


def casing(a) -> None:
    paras = [json.loads(l)["text"] for l in open(a.inputs[0], encoding="utf8")]
    held, rest = paras[: a.holdout], paras[a.holdout:]
    table = build_casing(rest)
    Path(a.out).write_text(json.dumps(table, ensure_ascii=False))
    print(f"{len(table):,} words with a non-lowercase casing -> {a.out}")
    n = ok = cap_gold = cap_pred = cap_ok = 0
    for p in held:
        gold = p.split()
        pred = truecase(p.lower(), table).split()
        for g, t in zip(gold, pred):
            n += 1
            ok += g == t
            gc, tc = g[:1].isupper(), t[:1].isupper()
            cap_gold += gc
            cap_pred += tc
            cap_ok += gc and tc
    print(f"held-out words {n:,}: exact casing {100 * ok / n:.2f}%; capitalised words: "
          f"recall {100 * cap_ok / cap_gold:.2f}%, precision {100 * cap_ok / cap_pred:.2f}%")


def indo4b(a) -> None:
    import tarfile

    table = json.loads(Path(a.inputs[1]).read_text())
    frozen = frozen_keys()
    rng = random.Random(a.seed)
    seen = set()
    stats = collections.Counter()
    out = Path(a.out)
    with tarfile.open(a.inputs[0], "r:xz") as tar, open(out, "w", encoding="utf8") as fh:
        for member in tar:
            name = Path(member.name).name
            rate = INDO4B_SAMPLE.get(name)
            if not member.isfile() or rate is None:
                continue
            words = 0
            block = []
            for raw in tar.extractfile(member):
                line = raw.decode("utf8", "replace").strip()
                if line:
                    block.append(line)
                if len(block) < BLOCK:
                    continue
                lines, block = block, []
                if rate < 1 and rng.random() >= rate:
                    continue
                lines = [l for l in lines if sentence_key(l) not in frozen]
                p = truecase(" ".join(lines), table)
                if len(p.split()) < 12 or hash(p) in seen:
                    stats[f"{name}: dropped"] += 1
                    continue
                seen.add(hash(p))
                fh.write(json.dumps({"text": p}, ensure_ascii=False) + "\n")
                words += len(p.split())
            stats[f"{name}: words"] = words
            print(f"{name}: {words:,} words", flush=True)
    for k, v in stats.items():
        print(f"  {k:40} {v:,}")


def mix(a) -> None:
    lines = []
    for f in a.inputs:
        lines += open(f, encoding="utf8").readlines()
    random.Random(a.seed).shuffle(lines)
    with open(a.out, "w", encoding="utf8") as fh:
        fh.writelines(lines)
    print(f"{len(lines):,} paragraphs -> {a.out}")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("source", choices=["wikipedia", "casing", "indo4b", "mix"])
    ap.add_argument("out")
    ap.add_argument("inputs", nargs="+")
    ap.add_argument("--max-words", type=int, default=0)
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--holdout", type=int, default=20000)
    a = ap.parse_args()
    {"wikipedia": wikipedia, "casing": casing, "indo4b": indo4b, "mix": mix}[a.source](a)


if __name__ == "__main__":
    main()

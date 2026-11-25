"""Inventory of every pinned source: size, labels, casing, duplicates and leakage.

Usage: python scripts/inventory.py ASSETS_DIR OUT_JSON OUT_MD
"""

from __future__ import annotations

import collections
import json
import sys
from pathlib import Path

import yaml

sys.path.insert(0, str(Path(__file__).parent))
from common import read_column_file, read_conllu, read_wikiann, sentence_key, tags_to_spans  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent


def cased_share(sents) -> float:
    alpha = [t for s in sents for t in s if t[:1].isalpha()]
    return round(sum(t[0].isupper() for t in alpha) / max(len(alpha), 1), 3)


def main(assets: Path, out_json: Path, out_md: Path) -> None:
    cfg = yaml.safe_load(open(ROOT / "mappings/ner_label_map.yaml"))
    rows = []          # one per (source, split)
    keys = {}          # (source, split) -> set of sentence keys

    # --- UD ---------------------------------------------------------------
    for f in sorted((assets / "ud").glob("*.conllu")):
        name = f.stem.replace("-ud", "")             # id_gsd-train
        tb, split = name.split("_", 1)[1].split("-")
        sents = read_conllu(f)
        upos = collections.Counter(u for s in sents for u in s.upos)
        rows.append({
            "source": f"ud-{tb}", "split": split, "kind": "ud",
            "sentences": len(sents), "tokens": sum(len(s.words) for s in sents),
            "labels": dict(upos.most_common()),
            "xpos_tagset_size": len({x for s in sents for x in s.xpos}),
            "cased": cased_share([s.words for s in sents]),
        })
        keys[(f"ud-{tb}", split)] = {sentence_key(s.words) for s in sents}

    # --- NER --------------------------------------------------------------
    for src, spec in cfg["sources"].items():
        d = assets / "ner" / spec.get("dir", src)
        for split, fname in spec["splits"].items():
            path = d / fname
            sents = read_wikiann(path) if fname.endswith(".parquet") else read_column_file(path)
            spans = collections.Counter()
            unknown = collections.Counter()
            for s in sents:
                for _, _, lab in tags_to_spans(s.tags, spec["scheme"]):
                    (spans if lab in spec["labels"] else unknown)[lab] += 1
            rows.append({
                "source": src, "split": split, "kind": "ner", "role": spec["role"],
                "sentences": len(sents), "tokens": sum(len(s.tokens) for s in sents),
                "labels": dict(spans.most_common()), "unmapped_labels": dict(unknown),
                "cased": cased_share([s.tokens for s in sents]),
                "untagged_lines": sum(s.meta.get("untagged", 0) for s in sents),
            })
            keys[(src, split)] = {sentence_key(s.tokens) for s in sents}

    # --- POS --------------------------------------------------------------
    for src, files in {"idn-tagged": {"all": "idn/Indonesian_Manually_Tagged_Corpus.tsv"},
                       "posp": {"train": "posp/train.txt", "dev": "posp/dev.txt", "test": "posp/test.txt"}}.items():
        for split, fname in files.items():
            sents = read_column_file(assets / "pos" / fname)
            tags = collections.Counter(t.removeprefix("B-") for s in sents for t in s.tags)
            rows.append({
                "source": src, "split": split, "kind": "pos",
                "sentences": len(sents), "tokens": sum(len(s.tokens) for s in sents),
                "labels": dict(tags.most_common()),
                "cased": cased_share([s.tokens for s in sents]),
            })
            keys[(src, split)] = {sentence_key(s.tokens) for s in sents}

    # --- Overlap ----------------------------------------------------------
    names = list(keys)
    overlap = []
    for i, a in enumerate(names):
        for b in names[i + 1:]:
            n = len(keys[a] & keys[b])
            if n:
                overlap.append({"a": "/".join(a), "b": "/".join(b), "shared_sentences": n})
    overlap.sort(key=lambda r: -r["shared_sentences"])

    # Leakage: a frozen test sentence that also appears in any train/dev split
    # that a model in this project may train on.
    test_sets = [k for k in names if k[1] == "test"]
    train_sets = [k for k in names if k[1] in ("train", "dev", "all")]
    leakage = []
    for t in test_sets:
        for tr in train_sets:
            n = len(keys[t] & keys[tr])
            if n:
                leakage.append({"test": "/".join(t), "train": "/".join(tr), "shared_sentences": n,
                                "share_of_test": round(n / len(keys[t]), 3)})
    leakage.sort(key=lambda r: -r["shared_sentences"])

    result = {"splits": rows, "overlap": overlap, "leakage": leakage}
    out_json.parent.mkdir(parents=True, exist_ok=True)
    out_json.write_text(json.dumps(result, indent=2, ensure_ascii=False))
    out_md.parent.mkdir(parents=True, exist_ok=True)
    out_md.write_text(render_md(result))
    print(f"Wrote {out_json} and {out_md}")


def render_md(r: dict) -> str:
    L = ["# Data inventory (generated)", "",
         "Generated by `scripts/inventory.py` from the pinned assets in `project.yml`. Do not edit by hand.", "",
         "## Sizes", "",
         "| Source | Split | Kind | Sentences | Tokens | Capitalised | Labels (spans for NER, tags for POS/UD) |",
         "|---|---|---|---:|---:|---:|---|"]
    for s in r["splits"]:
        labs = ", ".join(f"{k} {v}" for k, v in list(s["labels"].items())[:12])
        if len(s["labels"]) > 12:
            labs += f", … ({len(s['labels'])} total)"
        extra = f" **unmapped: {s['unmapped_labels']}**" if s.get("unmapped_labels") else ""
        L.append(f"| {s['source']} | {s['split']} | {s['kind']} | {s['sentences']:,} | {s['tokens']:,} | "
                 f"{s['cased']:.0%} | {labs}{extra} |")
    L += ["", "## Test-set leakage", "",
          "A frozen test sentence that also appears in a train/dev split (case- and punctuation-insensitive match).", ""]
    if r["leakage"]:
        L += ["| Test split | Also in | Shared | Share of test |", "|---|---|---:|---:|"]
        L += [f"| {x['test']} | {x['train']} | {x['shared_sentences']} | {x['share_of_test']:.1%} |" for x in r["leakage"]]
    else:
        L.append("None found.")
    L += ["", "## All cross-split overlaps", "", "| A | B | Shared sentences |", "|---|---|---:|"]
    L += [f"| {x['a']} | {x['b']} | {x['shared_sentences']} |" for x in r["overlap"]]
    return "\n".join(L) + "\n"


if __name__ == "__main__":
    main(Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3]))

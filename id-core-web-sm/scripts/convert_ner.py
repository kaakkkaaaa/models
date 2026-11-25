"""Convert NER sources to .spacy in the Phase 0 baseline schema.

Usage: python scripts/convert_ner.py ASSETS_NER_DIR LABEL_MAP OUT_DIR

Outputs, per source and split: <source>-<split>.spacy
plus gold-train.spacy / gold-dev.spacy = union of `baseline_train` sources.

Label handling (mappings/ner_label_map.yaml):
- baseline label (PERSON/ORG/PLACE): kept as an entity.
- "missing": the span is an entity outside the baseline schema; its tokens are
  set to missing (unknown), so the model is not taught they are O.
- "O": not a named entity under OntoNotes rules; tokens become O.
All tokens outside any span are O.

Training/dev sentences matching any frozen test sentence are dropped.
"""

from __future__ import annotations

import collections
import json
import sys
from pathlib import Path

import spacy
import yaml
from spacy.tokens import Doc, DocBin

sys.path.insert(0, str(Path(__file__).parent))
from common import guess_spaces, read_column_file, read_wikiann, sentence_key, tags_to_spans  # noqa: E402
from frozen import frozen_keys  # noqa: E402


def to_doc(vocab, tokens, tags, spec, stats) -> Doc:
    doc = Doc(vocab, words=tokens, spaces=guess_spaces(tokens))
    ents, missing = [], []
    for start, end, src_label in tags_to_spans(tags, spec["scheme"]):
        mapped = spec["labels"].get(src_label, {}).get("baseline")
        if mapped is None:
            stats["unmapped"][src_label] += 1
            missing.append(doc[start:end])
        elif mapped == "missing":
            stats["missing"][src_label] += 1
            missing.append(doc[start:end])
        elif mapped == "O":
            stats["dropped_to_O"][src_label] += 1
        else:
            stats["kept"][mapped] += 1
            ents.append(doc.char_span(doc[start].idx, doc[end - 1].idx + len(doc[end - 1]), label=mapped))
    doc.set_ents(ents, missing=missing, default="outside")
    return doc


def main(src: Path, label_map: Path, out: Path) -> None:
    cfg = yaml.safe_load(open(label_map))
    vocab = spacy.blank("id").vocab
    frozen = frozen_keys()
    out.mkdir(parents=True, exist_ok=True)
    report = {}
    pooled = {"train": DocBin(), "dev": DocBin()}
    for name, spec in cfg["sources"].items():
        d = src / spec.get("dir", name)
        for split, fname in spec["splits"].items():
            path = d / fname
            sents = read_wikiann(path) if fname.endswith(".parquet") else read_column_file(path)
            stats = {k: collections.Counter() for k in ("kept", "missing", "dropped_to_O", "unmapped")}
            db = DocBin()
            dropped = 0
            for s in sents:
                if split != "test" and sentence_key(s.tokens) in frozen:
                    dropped += 1
                    continue
                doc = to_doc(vocab, s.tokens, s.tags, spec, stats)
                db.add(doc)
                if name in cfg["baseline_train"] and split in pooled:
                    pooled[split].add(doc)
            db.to_disk(out / f"{name}-{split}.spacy")
            report[f"{name}-{split}"] = {"docs": len(db), "dropped_frozen_overlap": dropped,
                                         **{k: dict(v) for k, v in stats.items()}}
            print(f"{name}-{split}: {len(db)} docs, dropped {dropped} frozen-overlap; kept {dict(stats['kept'])}; "
                  f"missing {dict(stats['missing'])}")
    for split, db in pooled.items():
        db.to_disk(out / f"gold-{split}.spacy")
        print(f"gold-{split}.spacy: {len(db)} docs from {cfg['baseline_train']}")
    (out / "conversion-report.json").write_text(json.dumps(report, indent=2))


if __name__ == "__main__":
    main(Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3]))

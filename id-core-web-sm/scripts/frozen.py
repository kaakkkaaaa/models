"""The single list of frozen test sets, and the training-side dedupe filter.

Any sentence in a frozen test set must never reach training data, LLM prompts
or few-shot examples. Converters call ``frozen_keys()`` and drop matches.
"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from common import read_column_file, read_conllu, sentence_key  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent

# Raw files (relative to the project root). Converted .spacy counterparts are
# listed in scripts/freeze.py and hashed together with these.
FROZEN_UD = [
    "assets/ud/id_gsd-ud-test.conllu",
    "assets/ud/id_csui-ud-test.conllu",
    "assets/ud/id_pud-ud-test.conllu",
]
FROZEN_NER = [
    "assets/ner/nergrit/test.txt",
    "assets/ner/nerp/test.txt",
    "assets/ner/nerui/test.tsv",
    "assets/ner/nerugm/test.tsv",
    "assets/ner/singgalang/goldstandard-0811.txt",
]


def frozen_keys(root: Path = ROOT) -> set[str]:
    keys: set[str] = set()
    for f in FROZEN_UD:
        keys |= {sentence_key(s.words) for s in read_conllu(root / f)}
    for f in FROZEN_NER:
        keys |= {sentence_key(s.tokens) for s in read_column_file(root / f)}
    # Manually annotated NER-18 test batches, once they exist.
    for f in sorted((root / "annotation/ner-test").glob("*.jsonl")):
        import json

        for line in open(f, encoding="utf8"):
            keys.add(sentence_key(json.loads(line)["text"]))
    return keys

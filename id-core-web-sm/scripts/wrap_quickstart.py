"""Put a quickstart-trained pipeline (configs/quickstart.cfg) inside this project's
non-trained parts, to compare training setups with the tokenizer held fixed.

Usage: python scripts/wrap_quickstart.py QS_MODEL TOKENIZER_MODEL OUT [--lemma-data JSON] [--rules-conventions v0.1|v0.2]

Copies QS_MODEL to OUT, swaps spaCy's default Indonesian tokenizer for the UD-style
one of TOKENIZER_MODEL (id_ud_tokenizer.v1 and its word list, saved as a tokenizer/ folder), then adds
id_lemma_fallback after the lemmatizer (with --lemma-data) and id_rule_ner after ner.
The trained components are unchanged.
"""

from __future__ import annotations

import argparse
import shutil
import sys
from pathlib import Path

import spacy
from spacy.util import load_config

sys.path.insert(0, str(Path(__file__).parent))
import id_lemma  # noqa: E402,F401
import id_rules  # noqa: E402,F401
import id_tokenizer  # noqa: E402,F401


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("qs")
    ap.add_argument("tok_model")
    ap.add_argument("out")
    ap.add_argument("--lemma-data")
    ap.add_argument("--rules-conventions", default="v0.2")
    a = ap.parse_args()
    out = Path(a.out)
    if out.exists():
        shutil.rmtree(out)
    shutil.copytree(a.qs, out)
    cfg = load_config(out / "config.cfg", interpolate=False)
    cfg["nlp"]["tokenizer"] = dict(load_config(Path(a.tok_model) / "config.cfg", interpolate=False)["nlp"]["tokenizer"])
    cfg.to_disk(out / "config.cfg")
    tok = Path(a.tok_model) / "tokenizer"  # a folder for id_ud_tokenizer.v1 (word list), a file for spaCy's own
    (shutil.rmtree if (out / "tokenizer").is_dir() else Path.unlink)(out / "tokenizer")
    (shutil.copytree if tok.is_dir() else shutil.copy)(tok, out / "tokenizer")
    nlp = spacy.load(out)
    if a.lemma_data:
        nlp.add_pipe("id_lemma_fallback", after="trainable_lemmatizer").initialize(data_path=a.lemma_data)
    nlp.add_pipe("id_rule_ner", after="ner", config={"conventions": a.rules_conventions})
    nlp.to_disk(out)
    print(f"Saved {out}: {nlp.pipe_names}; tokenizer {type(nlp.tokenizer).__name__}")
    print([t.text for t in nlp("Bukunya dibaca anak-anak.")])


if __name__ == "__main__":
    main()

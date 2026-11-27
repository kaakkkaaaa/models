"""Combine the UD pipeline, the NER pipeline and the rule entities into one pipeline.

Usage: python scripts/assemble.py UD_MODEL NER_MODEL OUT_DIR [--with-idn]

--with-idn: the UD model was trained with IDN Tagged Corpus data, so the
pipeline is research-only (CC BY-NC-SA 4.0) and the metadata says so.

Result (same layout as en_core_web_sm):
  tokenizer (UD-style) -> tok2vec -> morphologizer -> trainable_lemmatizer -> parser
  -> ner (own tok2vec copy) -> id_rule_ner ; senter included but disabled.
Load with the code in scripts/ importable (or package with `spacy package --code`).
"""

from __future__ import annotations

import sys
from pathlib import Path

import spacy

sys.path.insert(0, str(Path(__file__).parent))
import id_rules  # noqa: E402,F401
import id_tokenizer  # noqa: E402,F401


def main(ud: str, ner: str, out: str, with_idn: bool = False) -> None:
    nlp = spacy.load(ud)
    ner_nlp = spacy.load(ner)
    # make the ner component self-contained before moving it to another pipeline
    ner_nlp.replace_listeners("tok2vec", "ner", ["model.tok2vec"])
    nlp.add_pipe("ner", source=ner_nlp, after="parser")
    nlp.add_pipe("id_rule_ner", after="ner")
    if "senter" in nlp.pipe_names:
        nlp.disable_pipe("senter")
    nlp.meta.update({
        "name": "core_web_sm",
        "version": "0.2.0" if with_idn else "0.1.0",
        "description": "Indonesian pipeline modelled on en_core_web_sm: UD-style tokenizer, morphologizer, "
                       "lemmatizer, parser, senter (disabled), ner and rule-based entities "
                       f"(labels: {', '.join(sorted(set(nlp.get_pipe('ner').labels)))}).",
        "sources": [
            {"name": "UD Indonesian-GSD r2.19", "license": "CC BY-SA 4.0"},
            {"name": "UD Indonesian-CSUI r2.19", "license": "CC BY-SA 4.0"},
            {"name": "NERGRIT (IndoNLU)", "license": "not stated"},
            {"name": "NERP (IndoNLU), truecased", "license": "not stated"},
            {"name": "NER UI / NER UGM (IndoLEM)", "license": "not stated"},
            {"name": "Wikidata place names", "license": "CC0"},
            {"name": "spacy-lookups-data id lemma table", "license": "MIT"},
        ],
        "license": ("CC BY-NC-SA 4.0: research only (IDN Tagged Corpus is non-commercial); NER data licences unconfirmed"
                    if with_idn else "CC BY-SA 4.0 (inherits ShareAlike from UD); NER data licences unconfirmed"),
    })
    if with_idn:
        nlp.meta["sources"].append({"name": "IDN Tagged Corpus (Dinakaramani et al. 2014), POS only",
                                    "license": "CC BY-NC-SA 4.0"})
    nlp.to_disk(out)
    print(f"Saved {out}: {nlp.pipe_names} (disabled: {nlp.disabled})")
    doc = nlp("Presiden Joko Widodo meresmikan Bandara Yogyakarta di Kabupaten Kulon Progo pada 28 Agustus 2020 "
              "dengan biaya Rp 11 triliun sesuai UU No. 2 Tahun 2012.")
    print([(e.text, e.label_) for e in doc.ents])
    print([(t.text, t.pos_, t.lemma_, t.dep_) for t in doc][:8])


if __name__ == "__main__":
    main(*sys.argv[1:4], with_idn="--with-idn" in sys.argv)

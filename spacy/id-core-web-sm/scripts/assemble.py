"""Combine the UD pipeline, the NER pipeline and the rule entities into one pipeline.

Usage: python scripts/assemble.py UD_MODEL NER_MODEL OUT_DIR [--with-idn] [--pretrained] [--version X.Y.Z]
       [--lemma-data LEMMA_DATA.json] [--senter SENTER_MODEL] [--claude-ner] [--claude-ner-wiki]
       [--rules-conventions v0.1|v0.2]

--with-idn: the UD model was trained with IDN Tagged Corpus data, so the
pipeline is research-only (CC BY-NC-SA 4.0) and the metadata says so.
--pretrained: both models started from tok2vec weights pretrained on
Wikipedia + truecased Indo4B (docs/08-pretraining.md); listed as sources.
--version: defaults to 0.2.0 with --with-idn, else 0.1.0.
--lemma-data: add id_lemma_fallback (scripts/id_lemma.py) after the lemmatizer, with this data.
--senter: replace the UD model's small senter with a standalone one (configs/senter.cfg), placed
  before the parser and enabled; the parser keeps its sentence boundaries (docs/10-silver-trees.md).
--rules-conventions: span conventions of the id_rule_ner component (scripts/id_rules.py); v0.2 follows
  guideline v0.2 (D1, D14, D15). Default v0.1, as in releases up to 0.6.0.
--claude-ner: the NER model was trained with UD train sentences annotated with 18 labels by an LLM
  (docs/12-ner18-claude-data.md); listed as a source. --claude-ner-wiki: also the LLM-annotated
  Wikipedia sentences (from 0.6.0 on).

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
import id_lemma  # noqa: E402,F401
import id_rules  # noqa: E402,F401
import id_tokenizer  # noqa: E402,F401


def main(ud: str, ner: str, out: str, with_idn: bool = False, pretrained: bool = False,
         version: str | None = None, lemma_data: str | None = None, senter: str | None = None,
         claude_ner: bool | str = False, rules_conventions: str = "v0.1") -> None:
    nlp = spacy.load(ud)
    ner_nlp = spacy.load(ner)
    ud_uses_vectors = bool(nlp.vocab.vectors.shape[0])  # UD model trained with static vectors (md 0.2.0+)
    # an NER model trained with static vectors (id-core-web-md) needs them in the pipeline's vocab;
    # the UD model may have been trained without (it then ignores them)
    if ner_nlp.vocab.vectors.shape[0] and not nlp.vocab.vectors.shape[0]:
        nlp.vocab.vectors = ner_nlp.vocab.vectors
        nlp.meta["vectors"] = ner_nlp.meta.get("vectors", {})
    # make the ner component self-contained before moving it to another pipeline
    ner_nlp.replace_listeners("tok2vec", "ner", ["model.tok2vec"])
    nlp.add_pipe("ner", source=ner_nlp, after="parser")
    nlp.add_pipe("id_rule_ner", after="ner", config={"conventions": rules_conventions})
    if lemma_data:
        nlp.add_pipe("id_lemma_fallback", after="trainable_lemmatizer").initialize(data_path=lemma_data)
    if senter:
        if "senter" in nlp.component_names:
            nlp.enable_pipe("senter")
            nlp.remove_pipe("senter")
        sen_nlp = spacy.load(senter)
        sen_nlp.replace_listeners("tok2vec", "senter", ["model.tok2vec"])
        nlp.add_pipe("senter", source=sen_nlp, before="parser")
    elif "senter" in nlp.pipe_names:
        nlp.disable_pipe("senter")
    has_vectors = bool(nlp.vocab.vectors.shape[0])
    rows, n_keys = nlp.vocab.vectors.shape[0], nlp.vocab.vectors.n_keys
    size = "sm" if not has_vectors else ("md" if rows < n_keys else "lg")  # lg: one vector per word, no pruning
    nlp.meta.update({
        "name": "core_web_sm",
        "version": version or ("0.2.0" if with_idn else "0.1.0"),
        "description": (f"Indonesian pipeline modelled on en_core_web_{size}: UD-style tokenizer, "
                        "morphologizer, lemmatizer, parser, senter (disabled), ner and rule-based entities "
                        f"(labels: {', '.join(sorted(set(nlp.get_pipe('ner').labels)))})"
                        + (f"; static word vectors ({nlp.vocab.vectors.shape[0]:,} rows, {nlp.vocab.vectors.n_keys:,} words, "
                           f"{'pruned ' if size == 'md' else ''}fastText cc.id.300) used by " + ("all components." if ud_uses_vectors else "ner.")
                           if has_vectors else ".")),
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
    if lemma_data:
        nlp.meta["sources"].append({"name": "spacy-lookups-data Indonesian lemma lookup table (lemma fallback)",
                                    "license": "MIT"})
    if claude_ner:
        nlp.meta["sources"].append({"name": "UD Indonesian-GSD and -CSUI train sentences, 18-label NER annotated by "
                                            "an LLM, not human-verified (0.5.0: 2,000; 0.6.0: 4,675)",
                                    "license": "CC BY-SA 4.0"})
        if claude_ner == "wiki":
            nlp.meta["sources"].append({"name": "Indonesian Wikipedia sentences (2,000) picked for rare labels, 18-label "
                                                "NER annotated by an LLM, not human-verified",
                                        "license": "CC BY-SA 3.0 / 4.0"})
    if has_vectors:
        nlp.meta["sources"].append({"name": "fastText Indonesian word vectors cc.id.300 (Grave et al. 2018; Common Crawl + "
                                            "Wikipedia), " + (f"pruned to {rows:,} rows / {n_keys:,} words" if rows < n_keys
                                                               else f"{rows:,} most frequent words, not pruned"),
                                    "license": "CC BY-SA 3.0"})
    if pretrained:
        nlp.meta["sources"] += [
            {"name": "Indonesian Wikipedia 2023-11-01 (tok2vec pretraining text)", "license": "CC BY-SA 3.0 / GFDL"},
            {"name": "Indo4B sample, truecased (tok2vec pretraining text)",
             "license": "stated CC0 by SEACrowd; contents are third-party web, news and subtitle text"},
        ]
    nlp.to_disk(out)
    print(f"Saved {out}: {nlp.pipe_names} (disabled: {nlp.disabled})")
    doc = nlp("Susi Susanti meraih medali emas Olimpiade Barcelona 1992 untuk Indonesia. Bandara Internasional "
              "Yogyakarta di Kabupaten Kulon Progo diresmikan pada 28 Agustus 2020 dengan biaya Rp 11 triliun "
              "sesuai UU No. 2 Tahun 2012.")
    print([(e.text, e.label_) for e in doc.ents])
    print([(t.text, t.pos_, t.lemma_, t.dep_) for t in doc][:8])


if __name__ == "__main__":
    args = sys.argv[1:]
    version = args[args.index("--version") + 1] if "--version" in args else None
    lemma_data = args[args.index("--lemma-data") + 1] if "--lemma-data" in args else None
    senter = args[args.index("--senter") + 1] if "--senter" in args else None
    main(*args[:3], with_idn="--with-idn" in args, pretrained="--pretrained" in args, version=version,
         lemma_data=lemma_data, senter=senter, claude_ner="wiki" if "--claude-ner-wiki" in args else "--claude-ner" in args,
         rules_conventions=args[args.index("--rules-conventions") + 1] if "--rules-conventions" in args else "v0.1")

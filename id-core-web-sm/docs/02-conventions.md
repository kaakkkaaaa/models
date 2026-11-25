# 02 · Conventions

These decisions apply to every piece of data in the project: converted, silver, LLM-assisted or manually annotated. If new data breaks one of them, fix the data, not the convention. To change a convention, edit this file first and re-run the whole pipeline.

## Tokenization: UD syntactic words

Tokens are **UD syntactic words**, following revised UD Indonesian-GSD (v2.9+) and CSUI. Concretely:

| Phenomenon | Rule | Example |
|---|---|---|
| Enclitics -nya, -ku, -mu, -lah, -kah, -pun, -tah | Separate token | `bukunya` → `buku` `nya`; `Apakah` → `Apa` `kah` |
| Proclitics ku-, kau- | Separate token | `kuambil` → `ku` `ambil` |
| Reduplication | **One** token | `anak-anak`, `konsep-konsep`, `berlari-lari` |
| Ordinals with ke- | As in GSD | `ke-3` |
| Decades | As in GSD | `1990-an` |
| Abbreviations | One token including the period | `No.`, `dll.`, `Jl.`, `Prof.` |

The pieces always join back into the surface word, so the original text is preserved (checked: one exception in GSD dev).

**Status:** spaCy's default `id` tokenizer reaches token F ≈ 96% against these rules (`metrics/tokenizer-default.json`). Its main errors are unsplit clitics, split reduplications and some abbreviations. **Phase 1 task:** a clitic-aware tokenizer. A naive suffix rule would break `hanya`, `punya`, `tanya` and `dunia`, so splitting must be checked against a lexicon (KBBI roots and the UD vocabulary), either as tokenizer exceptions or as a custom tokenizer component.

Sources that use surface tokens (all NER sets, IDN, POSP) are converted to text and re-tokenized by the pipeline. NER spans are kept as character offsets, so they survive re-tokenization unless an entity boundary falls inside a word (e.g. `Jakartanya`), which is rare. `ner_annotations.py to-spacy` reports such cases.

## Sentences and documents

None of the UD treebanks mark document boundaries. Converters group 10 consecutive sentences into pseudo-documents so the sentence segmenter sees boundaries (`N_SENTS_PER_DOC` in `scripts/convert_ud.py`). Like `en_core_web_sm`, the parser decides sentence boundaries, and a separate `senter` component is trained as a faster alternative.

## Part of speech and morphology

- Predict **UPOS + UD FEATS** with the `morphologizer`. XPOS is dropped because it's inconsistent across treebanks (see [01](01-data-inventory.md#4-xpos-is-not-comparable-across-treebanks)).
- Follow UD Indonesian choices even where they're surprising:
  - `yang` is PRON
  - possessive `nya` is DET or PRON
  - ordinals are ADJ
  - `persen` and `Rp` are NOUN
  - modals and aspect markers (`akan`, `telah`, `sudah`, `bisa`, `harus`) are AUX
  - `adalah` is AUX
  - `masih` is ADV
- Mapping tables from other tagsets:
  - [`mappings/idn_to_upos.tsv`](../mappings/idn_to_upos.tsv): measured on 13,988 tokens aligned with CSUI train. Most tags are ≥ 0.9 accurate; SC, CD, MD, PRP and JJ need the word-level exceptions in [`mappings/generated/idn_upos_word_exceptions.tsv`](../mappings/generated/idn_upos_word_exceptions.tsv). There is one systematic difference: IDN tags title words inside names (`Gubernur`, `Menteri Keuangan`) as NNP, while UD tags them NOUN.
  - [`mappings/posp_to_upos.tsv`](../mappings/posp_to_upos.tsv): based on frequent words only (POSP shares no sentences with UD). Treat as medium confidence.
- Data from another tagset is added as **tagger-only** examples (no heads), so it never affects the parser.

## Lemmas

Lemmas follow UD Indonesian: affixes are stripped (`membaca` → `baca`, `perusahaan` → `usaha`), reduplicated plurals reduce to the base (`anak-anak` → `anak`), and clitics are lemmatized separately (`nya` → `dia` in 1,172 of 1,371 GSD-train cases, otherwise `nya`). The lemmatizer is spaCy's `trainable_lemmatizer` (edit trees) trained on UD lemmas. Silver lemmas from MorphInd, Aksara or Sastrawi must be checked against these rules before use.

## Named entities

- **Target schema:** the 18 OntoNotes 5.0 labels, defined for Indonesian in [03-ner-guideline.md](03-ner-guideline.md).
- **Phase 0 baseline schema:** PERSON, ORG, PLACE, the only labels every gold source shares. PLACE becomes GPE / LOC / FAC in Phase 1.
- **Partial annotation:** when a source annotates only some types, spans of the types it does annotate but outside the schema are set to *missing*, not O ([`ner_label_map.yaml`](../mappings/ner_label_map.yaml)). For example, NER UGM's TIME/QUANTITY tokens are missing, so the model isn't taught that dates aren't entities.
- **Casing:** sources must be cased. Lowercased sources (NERP) are excluded until truecased.

## Data hygiene

- No sentence from a frozen test set may appear in training data, dev data, LLM prompts or few-shot examples ([04](04-test-sets.md)).
- Every source is pinned. Upgrading a source means changing its URL in `project.yml`, re-running `inventory`, and noting the change in the README.

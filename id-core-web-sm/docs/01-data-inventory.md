# 01 · Data inventory and licences

Every source is pinned in [`project.yml`](../project.yml) to a commit (GitHub) or revision (Hugging Face) and downloaded with `weasel assets`. Raw data is **not** committed, because several sources forbid redistribution.

Counts, label distributions and the full overlap matrix are generated in [`generated/inventory.md`](generated/inventory.md) by `weasel run inventory`.

> Licence notes are a summary of what each source states, not legal advice. If the model will be used commercially or redistributed, confirm with the dataset authors.

## Sources

| Source | Layer | Text | Size (sent.) | Licence (as stated) | Commercial use | Use in this project |
|---|---|---|---:|---|---|---|
| UD Indonesian-GSD r2.19 | UPOS, feats, lemma, deps | Web, news | 4,482 / 559 / 557 | CC BY-SA 4.0 | Yes, with attribution and ShareAlike | **Main treebank.** Train + dev; test frozen |
| UD Indonesian-CSUI r2.19 | same | Formal news (mostly economic) | 656 / – / 374 | CC BY-SA 4.0 | Yes, BY-SA | Train; test frozen |
| UD Indonesian-PUD r2.19 | same | Translated news + Wikipedia | – / – / 1,000 | CC BY-SA 3.0 | Yes, BY-SA | Test only (frozen) |
| NERGRIT (IndoNLU) | NER: PERSON, PLACE, ORGANISATION | Wikipedia-like | 1,672 / 209 / 209 | Not stated (IndoNLU code is Apache-2.0/MIT) | Unclear: ask | Baseline NER train; test frozen |
| NERP (IndoNLU) | NER: PPL, PLC, EVT, IND, FNB | News | 6,720 / 840 / 840 | Not stated | Unclear: ask | **Excluded from baseline: all lowercase**; test frozen |
| NER UI (IndoLEM, fold 01) | NER: PER, LOC, ORG | News | 1,530 / 170 / 426 | Not stated | Unclear: ask | Baseline NER train; test frozen |
| NER UGM (IndoLEM, fold 01) | NER: PER, LOC, ORG, TIME, QTY | News (includes translated WSJ text) | 1,687 / 187 / 469 | Not stated | Unclear: ask | Baseline NER train; test frozen |
| SINGGALANG | NER (silver, IO tags) | Wikipedia | 48,957 | Not stated ("may be used for free"; cite) | Unclear | Converted, not trained on in Phase 0 |
| Luthfi et al. (2014) gold | NER (IO tags) | Wikipedia | 100 docs (14k tokens) | Not stated | Unclear | Extra NER test set (frozen) |
| WikiANN id | NER (silver) | Wikipedia titles/anchors | 20,000 / 10,000 / 10,000 | Listed as "unknown" | Unclear | Converted, not trained on in Phase 0 |
| IDN Tagged Corpus (CSUI) | POS (23 tags) | News | 10,030 | **CC BY-NC-SA 4.0**, and "no public copies without permission" | **No** | Mapping study only; see warning below |
| Kurniawan & Aji (2018) splits | 5-fold split indices for IDN | – | – | MIT | Yes | Pinned for later use |
| POSP (IndoNLU) | POS (26 tags) | News (same text as NERP) | 6,720 / 840 / 840 | Not stated | Unclear: ask | Mapping table only; lowercase |

## Findings that change the plan

### 1. IDN Tagged Corpus is non-commercial
CC BY-NC-SA 4.0 forbids commercial use, and the authors also ask that no public copies be made. A model trained on it inherits the restriction in practice. **If the pipeline may be used commercially, leave it out of training**, or get written permission from the authors (contact listed in the corpus README). It is still useful for studying tags, which is how it's used here.

### 2. NERP and POSP are fully lowercased, and they are the same corpus
Of 156,409 tokens, 0% are capitalised, and 6,390 of 6,720 train sentences are shared between the two. Training a cased NER model on lowercased entities teaches it to ignore capitalisation, which is the strongest NER cue in Indonesian. Phase 1 option: truecase NERP (using a truecaser trained on the cased sources, then a spot check) before use.

### 3. Test-set leakage between sources
From [`generated/inventory.md`](generated/inventory.md):

| Frozen test set | Also appears in | Share of the test set |
|---|---|---:|
| UD CSUI test | IDN Tagged Corpus | **95.7%** (CSUI was built from the same UI corpus) |
| NERGRIT test | SINGGALANG | **51.2%** (both Wikipedia) |
| NER UGM test | NERP train / POSP train | **37.3%** |
| NERP test | NER UGM train | 11.3% |
| WikiANN test | WikiANN train | 20.0% (duplicate short titles) |

**Rule:** every converter drops training and dev sentences that match any frozen test sentence (case- and punctuation-insensitive), via [`scripts/frozen.py`](../scripts/frozen.py). For example, NER UGM train lost 97 sentences and NERP train lost 245. WikiANN's own test split is not clean enough to report results on.

### 4. XPOS is not comparable across treebanks
GSD's XPOS column uses MorphInd tags (46 distinct), CSUI's uses Penn-style tags (26–28), and PUD has none. The pipeline therefore predicts UPOS + FEATS (morphologizer), not XPOS. This differs from `en_core_web_sm`, which predicts Penn Treebank tags and maps them to UPOS.

### 5. NER label sets cover 3 of the 18 OntoNotes types reliably
Only PERSON, ORG and a PLACE label are shared by all gold sets. PLACE has to be split into GPE / LOC / FAC. NER UGM's TIME/QUANTITY and NERP's EVT/IND need relabelling, and their span boundaries differ from OntoNotes (e.g. "12 kota" vs. CARDINAL "12"). NERP's FNB is generic food ("rendang", "nasi goreng"), which isn't a named entity in OntoNotes. See [`mappings/ner_label_map.yaml`](../mappings/ner_label_map.yaml).

### 6. Other format quirks the Phase 1 converters must handle
- SINGGALANG and the Luthfi gold set use IO tags, so two adjacent entities of the same type merge into one span.
- The IDN corpus drops quotation marks, writes clitics as `menurut-nya`, and has tokens containing spaces (`laba bersih`, `menarik diri`).
- POSP attaches clitics (`pihaknya` tagged PRK) and has multi-word tokens (`salah satu`, `selain itu`).
- The NER UI/UGM folds overlap each other. Only fold 01 is used, so its test split is never in training.

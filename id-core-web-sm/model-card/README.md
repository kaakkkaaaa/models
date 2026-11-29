---
language:
- id
license: cc-by-nc-sa-4.0
library_name: spacy
pipeline_tag: token-classification
tags:
- spacy
- token-classification
- dependency-parsing
- pos-tagging
- lemmatization
- ner
model-index:
- name: id_core_news_sm
  results:
  - task:
      type: token-classification
      name: POS (UPOS)
    dataset:
      type: universal_dependencies
      name: UD Indonesian-GSD r2.19 (test)
    metrics:
    - type: accuracy
      value: 0.9262
      name: UPOS accuracy
  - task:
      type: token-classification
      name: Dependency parsing
    dataset:
      type: universal_dependencies
      name: UD Indonesian-GSD r2.19 (test)
    metrics:
    - type: las
      value: 0.7393
      name: LAS
    - type: uas
      value: 0.8300
      name: UAS
  - task:
      type: token-classification
      name: NER (PERSON/ORG/PLACE)
    dataset:
      type: indolem/nerui
      name: NER UI (IndoLEM, fold 01 test)
    metrics:
    - type: f1
      value: 0.8351
      name: NER F1
---

# id_core_news_sm

A small Indonesian spaCy pipeline built the way `en_core_web_sm` is: CPU-only, no word vectors, about 17k words/s.

Components:
- a tokenizer that follows Universal Dependencies word segmentation;
- a morphologizer (UPOS + morphological features);
- a lemmatizer and a dependency parser;
- named entity recognition with the 18 OntoNotes labels;
- a sentence segmenter, included but disabled, as in English. The parser sets sentence boundaries.

> **Research use only.** Training data includes the IDN Tagged Corpus (CC BY-NC-SA 4.0). This model is licensed CC BY-NC-SA 4.0 and must not be used commercially. Several of the NER training sets have no stated licence ([details](#training-data-and-licences)).

| | |
|---|---|
| Version | 0.2.0 (replaces 0.0.4) |
| spaCy | ≥ 3.8, < 3.9 |
| Size | 13.7 MB wheel |
| Speed | ~17k words/s on an Apple M3 Pro CPU |

## Install and use

Install the wheel from [this link](https://huggingface.co/firqaaa/id_core_news_sm/resolve/main/id_core_news_sm-0.2.0-py3-none-any.whl):

```bash
pip install <wheel URL>
```

```python
import spacy

nlp = spacy.load("id_core_news_sm")
doc = nlp("Presiden Joko Widodo meresmikan Bandara Yogyakarta di Kabupaten Kulon Progo "
          "pada 28 Agustus 2020 dengan biaya Rp 11 triliun. Bukunya dibaca warga Tionghoa.")

print([(e.text, e.label_) for e in doc.ents])
# [('Joko Widodo', 'PERSON'), ('Bandara Yogyakarta', 'FAC'), ('Kabupaten Kulon Progo', 'GPE'),
#  ('28 Agustus 2020', 'DATE'), ('Rp 11 triliun', 'MONEY'), ('Tionghoa', 'NORP')]
print([(t.text, t.pos_, t.lemma_, t.dep_) for t in doc][:4])
# [('Presiden', 'PROPN', 'Presiden', 'nsubj'), ('Joko', 'PROPN', 'Joko', 'flat:name'), ...]
```

The wheel bundles the two custom components: the tokenizer (`id_ud_tokenizer.v1`) and the rule entity component (`id_rule_ner`). To load the files in this repo directly instead of the wheel, import `id_tokenizer.py` and `id_rules.py` first.

## What it does

| Component | Notes |
|---|---|
| Tokenizer | UD-style segmentation. Clitics are split off (`bukunya` → `buku nya`, `apakah` → `apa kah`) only when a word list confirms the rest is a word, so `hanya` and `punya` stay whole. Hyphenated words stay whole (`anak-anak`, `ke-3`, `1990-an`). |
| `morphologizer` | UPOS + UD features (not XPOS: the UD Indonesian treebanks use different XPOS tagsets). |
| `trainable_lemmatizer` | UD Indonesian lemmas, with affixes stripped (`meresmikan` → `resmi`). |
| `parser` | UD dependency relations; also sets sentence boundaries. |
| `ner` | All 18 OntoNotes labels: PERSON, NORP, FAC, ORG, GPE, LOC, PRODUCT, EVENT, WORK_OF_ART, LAW, LANGUAGE, DATE, TIME, PERCENT, MONEY, QUANTITY, ORDINAL, CARDINAL. |
| `id_rule_ner` | Rules for dates, times, money, percentages, quantities, ordinals, numbers, laws (`UU No. 11 Tahun 2008`), NORP, LANGUAGE, EVENT and WORK_OF_ART. It fills gaps left by `ner`, and fixes split date, number and law spans; it never overrides names. |

## Results

All scores are in % on frozen test sets that were never used for training or model selection. Evaluation is on raw text, so the pipeline's own tokenizer is included, which is how `en_core_web_sm` is reported.

**Tagging, lemmas and parsing** (UD r2.19 test sets):

| Test set | Token F | UPOS | Feats | Lemma | UAS | LAS | Sentence F |
|---|---:|---:|---:|---:|---:|---:|---:|
| GSD | 99.64 | 92.62 | 94.02 | 95.52 | 83.00 | 73.93 | 86.27 |
| CSUI | 98.99 | 94.09 | 94.07 | 89.51 | 79.18 | 68.83 | 87.40 |
| PUD | 99.43 | 92.60 | 90.64 | 79.81 | 80.78 | 65.01 | 88.84 |

For comparison, `en_core_web_sm` 3.8 reports LAS 89.9 on OntoNotes. It has about 13 times more training data than the ~116k words of UD Indonesian.

**NER on existing Indonesian test sets.** These annotate only persons, organisations and places, so GPE, LOC and FAC are scored together as PLACE, and other labels are ignored:

| Test set | F1 |
|---|---:|
| NER UI (IndoLEM, fold 01) | 83.51 |
| NER UGM (IndoLEM, fold 01) | 75.38 |
| NERGRIT (IndoNLU) | 64.71 |
| Luthfi et al. (2014) Wikipedia gold | 68.13 |
| NERP (IndoNLU), truecased | 71.96 |

**The full 18-label NER has no human-annotated Indonesian test set yet.** For development it was scored on a *silver* dev set: gold person, organisation and place spans, plus rule and LLM labels for the others. These numbers show tendencies and are **not** accuracy results:

| Label group | Silver dev F1 |
|---|---|
| Numbers, dates, times (PERCENT, TIME, QUANTITY, CARDINAL, ORDINAL, DATE, MONEY) | 81–98. Optimistic, because the same rules produced the labels. |
| NORP, LAW, GPE, FAC, LOC, PERSON, ORG | 73–90 |
| WORK_OF_ART, PRODUCT, EVENT | **44–54: unreliable** |
| LANGUAGE | Too few examples to estimate |

## Training data and licences

| Data | Used for | Licence |
|---|---|---|
| UD Indonesian-GSD and -CSUI r2.19 (train) | Tokenizer word list, tagging, lemmas, parsing | CC BY-SA 4.0 |
| IDN Tagged Corpus (Dinakaramani et al. 2014), mapped to UPOS | Extra POS data | **CC BY-NC-SA 4.0** |
| NERGRIT, NERP (IndoNLU); NER UI, NER UGM (IndoLEM) | NER (NERP truecased) | Not stated by the authors |
| Wikidata place names | Splitting PLACE into GPE / LOC / FAC in the training data | CC0 |
| spaCy lookup tables (`spacy-lookups-data`) | Tokenizer word list | MIT |
| Qwen3 8B (local, via Ollama) | Classified ~3,000 span types already marked in NERP as ORG / PRODUCT / EVENT / WORK_OF_ART / DATE | Labels only; no model text is in the pipeline |

Test sentences from every frozen test set were removed from all training data.

## Limitations

- **ORG is the weakest of the gold-backed labels.** PRODUCT, EVENT and WORK_OF_ART come from rules and LLM-classified spans of about 70–80% accuracy, and are unreliable.
- Merging GPE, LOC and FAC back into one place label costs some place recall compared with a single PLACE label. 15–30% of training place mentions could not be typed, so they were left out of training.
- **Mostly formal written Indonesian** (news, Wikipedia). Expect lower accuracy on social media, informal or regional-language text.
- The two UD treebanks segment some words differently (e.g. hyphenated ranges, `Tbk.`); the tokenizer follows GSD.

## Changes from 0.0.4

- spaCy 3.8, and a new tokenizer that follows UD word segmentation (token F about 96 → 99.0–99.6 against UD).
- A rule entity component, and the tagger (XPOS) removed.
- Retrained on UD r2.19, with IDN POS data and truecased NERP added.
- All scores are now reported on documented frozen test sets.

## Source

The full code, data pipeline and reports (Phase 0–2) are in the project repository under `id-core-web-sm/`: the data inventory, conventions, NER guideline and phase reports.

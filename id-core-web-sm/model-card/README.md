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
      value: 0.9315
      name: UPOS accuracy
  - task:
      type: token-classification
      name: Dependency parsing
    dataset:
      type: universal_dependencies
      name: UD Indonesian-GSD r2.19 (test)
    metrics:
    - type: las
      value: 0.7544
      name: LAS
    - type: uas
      value: 0.8401
      name: UAS
  - task:
      type: token-classification
      name: NER (PERSON/ORG/PLACE)
    dataset:
      type: indolem/nerui
      name: NER UI (IndoLEM, fold 01 test)
    metrics:
    - type: f1
      value: 0.8344
      name: NER F1
---

# id_core_news_sm

A small Indonesian spaCy pipeline built the way `en_core_web_sm` is: CPU-only, no word vectors, about 17k words/s. Since 0.3.0, its tok2vec layers start from weights pretrained on about 200M words of raw Indonesian text.

Components:
- a tokenizer that follows Universal Dependencies word segmentation;
- a morphologizer (UPOS + morphological features);
- a lemmatizer and a dependency parser;
- named entity recognition with the 18 OntoNotes labels;
- a sentence segmenter, included but disabled, as in English. The parser sets sentence boundaries.

> **Research use only.** Training data includes the IDN Tagged Corpus (CC BY-NC-SA 4.0). This model is licensed CC BY-NC-SA 4.0 and must not be used commercially. Several of the NER training sets have no stated licence ([details](#training-data-and-licences)).

| | |
|---|---|
| Version | 0.3.0 (replaces 0.2.0) |
| spaCy | ≥ 3.8, < 3.9 |
| Size | 13.7 MB wheel |
| Speed | ~17k words/s on an Apple M3 Pro CPU |

## Install and use

```bash
pip install https://huggingface.co/firqaaa/id_core_news_sm/resolve/main/id_core_news_sm-0.3.0-py3-none-any.whl
```

The 0.2.0 wheel is still in this repo: `id_core_news_sm-0.2.0-py3-none-any.whl`.

```python
import spacy

nlp = spacy.load("id_core_news_sm")
doc = nlp("Presiden Joko Widodo meresmikan Bandara Yogyakarta di Kabupaten Kulon Progo "
          "pada 28 Agustus 2020 dengan biaya Rp 11 triliun. Bukunya dibaca warga Tionghoa.")

print([(e.text, e.label_) for e in doc.ents])
# [('Joko Widodo', 'PERSON'), ('Bandara Yogyakarta', 'FAC'), ('Kabupaten Kulon Progo', 'GPE'),
#  ('28 Agustus 2020', 'DATE'), ('Rp 11 triliun', 'MONEY'), ('Tionghoa', 'NORP')]
print([(t.text, t.pos_, t.lemma_, t.dep_) for t in doc][:4])
# [('Presiden', 'PROPN', 'presiden', 'nsubj'), ('Joko', 'PROPN', 'Joko', 'flat:name'), ...]
```

The wheel bundles the two custom components: the tokenizer (`id_ud_tokenizer.v1`) and the rule entity component (`id_rule_ner`). To load the files in this repo directly instead of the wheel, import `id_tokenizer.py` and `id_rules.py` first.

## What it does

| Component | Notes |
|---|---|
| `tok2vec` | Pretrained with `spacy pretrain` (character objective) on Indonesian Wikipedia plus a truecased sample of Indo4B, then trained with each component. |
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
| GSD | 99.64 | 93.15 | 94.37 | 95.41 | 84.01 | 75.44 | 88.83 |
| CSUI | 98.99 | 94.05 | 94.05 | 89.17 | 79.37 | 68.99 | 86.52 |
| PUD | 99.43 | 92.84 | 90.82 | 79.87 | 81.49 | 66.25 | 90.53 |

These are the released pipeline's scores. Retrained with 3 random seeds, the same recipe averages LAS 75.42 ± 0.83 (GSD), 68.96 ± 1.41 (CSUI) and 66.32 ± 0.22 (PUD). Against 0.2.0's recipe that's +1.3, +0.2 and +1.3 LAS, with UPOS +0.3 on average and GSD sentence F +2.4.

For comparison, `en_core_web_sm` 3.8 reports LAS 89.9 on OntoNotes. It has about 13 times more training data than the ~116k words of UD Indonesian.

**NER on existing Indonesian test sets.** These annotate only persons, organisations and places, so GPE, LOC and FAC are scored together as PLACE, and other labels are ignored:

| Test set | F1 |
|---|---:|
| NER UI (IndoLEM, fold 01) | 83.44 |
| NER UGM (IndoLEM, fold 01) | 76.28 |
| NERGRIT (IndoNLU) | 63.25 |
| Luthfi et al. (2014) Wikipedia gold | 69.82 |
| NERP (IndoNLU), truecased | 72.72 |

Single-run NER scores vary by about ±1–2 F. Over 3 seeds the recipe averages NER UI 83.18, NER UGM 76.55, NERGRIT 65.38, Luthfi 69.33 and NERP 73.63.

**The full 18-label NER has no human-annotated Indonesian test set yet.** For development it was scored on a *silver* dev set: gold person, organisation and place spans, plus rule and LLM labels for the others. These numbers show tendencies and are **not** accuracy results:

| Label group | Silver dev F1 |
|---|---|
| Numbers, dates, times (PERCENT, TIME, QUANTITY, CARDINAL, ORDINAL, DATE, MONEY) | 81–98. Optimistic, because the same rules produced the labels. |
| LAW, NORP, GPE, LOC, PERSON, FAC, ORG | 72–100 (LAW has few examples) |
| WORK_OF_ART, PRODUCT, EVENT | **40–55: unreliable** |
| LANGUAGE | Too few examples to estimate |

## Training data and licences

| Data | Used for | Licence |
|---|---|---|
| UD Indonesian-GSD and -CSUI r2.19 (train) | Tokenizer word list, tagging, lemmas, parsing | CC BY-SA 4.0 |
| IDN Tagged Corpus (Dinakaramani et al. 2014), mapped to UPOS | Extra POS data | **CC BY-NC-SA 4.0** |
| NERGRIT, NERP (IndoNLU); NER UI, NER UGM (IndoLEM) | NER (NERP truecased) | Not stated by the authors |
| Wikidata place names | Splitting PLACE into GPE / LOC / FAC in the training data | CC0 |
| spaCy lookup tables (`spacy-lookups-data`) | Tokenizer word list | MIT |
| Indonesian Wikipedia, 2023-11-01 dump (105M words, filtered) | tok2vec pretraining (raw text, no labels) | CC BY-SA 3.0 / GFDL |
| Indo4B (IndoNLU): 99M words sampled from web, news and subtitle text, truecased | tok2vec pretraining (raw text, no labels) | Stated CC0 by SEACrowd; the texts themselves are third-party |
| Qwen3 8B (local, via Ollama) | Classified ~3,000 span types already marked in NERP as ORG / PRODUCT / EVENT / WORK_OF_ART / DATE | Labels only; no model text is in the pipeline |

Test sentences from every frozen test set were removed from all training data, including the pretraining text.

## Limitations

- **ORG is the weakest of the gold-backed labels.** PRODUCT, EVENT and WORK_OF_ART come from rules and LLM-classified spans of about 70–80% accuracy, and are unreliable.
- Merging GPE, LOC and FAC back into one place label costs some place recall compared with a single PLACE label. 15–30% of training place mentions could not be typed, so they were left out of training.
- **Mostly formal written Indonesian** (news, Wikipedia). Expect lower accuracy on social media, informal or regional-language text.
- The two UD treebanks segment some words differently (e.g. hyphenated ranges, `Tbk.`); the tokenizer follows GSD.

## Changes in 0.3.0

- tok2vec pretraining on Indonesian Wikipedia plus a truecased Indo4B sample (`spacy pretrain`, one pass over ~245M tokens).
- NER training data: rules now run on the pipeline's own tokenization, so bracketed news dates (`Senin (23/3/2016)`) are labelled whole, and standalone `(22/3)` dates no longer include the brackets.
- Scores are backed by 3-seed runs. Average LAS +0.9 and UPOS +0.3 over the three UD test sets, GSD sentence F +2.4; NER is flat to +1.7 F across the five test sets, except NER UI (−1.2).

## Changes in 0.2.0 (from 0.0.4)

- spaCy 3.8, and a new tokenizer that follows UD word segmentation (token F about 96 → 99.0–99.6 against UD).
- A rule entity component, and the tagger (XPOS) removed.
- Retrained on UD r2.19, with IDN POS data and truecased NERP added.
- All scores are now reported on documented frozen test sets.

## Source

The full code, data pipeline and reports are in the project repository under `id-core-web-sm/`: the data inventory, conventions, NER guideline, phase reports, the 3-seed noise study (docs/07) and the pretraining report (docs/08).

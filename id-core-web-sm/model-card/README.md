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
      name: Tokenization
    dataset:
      type: universal_dependencies
      name: UD Indonesian-GSD r2.19 (test)
    metrics:
    - type: f1
      value: 0.9964
      name: Token F1
  - task:
      type: token-classification
      name: POS (UPOS)
    dataset:
      type: universal_dependencies
      name: UD Indonesian-GSD r2.19 (test)
    metrics:
    - type: accuracy
      value: 0.9330
      name: UPOS accuracy
  - task:
      type: token-classification
      name: Morphological features
    dataset:
      type: universal_dependencies
      name: UD Indonesian-GSD r2.19 (test)
    metrics:
    - type: accuracy
      value: 0.9432
      name: Feats accuracy
  - task:
      type: token-classification
      name: Lemmatization
    dataset:
      type: universal_dependencies
      name: UD Indonesian-GSD r2.19 (test)
    metrics:
    - type: accuracy
      value: 0.8040
      name: Lemma accuracy
    - type: accuracy
      value: 0.9792
      name: Lemma accuracy (case-insensitive)
  - task:
      type: token-classification
      name: Dependency parsing
    dataset:
      type: universal_dependencies
      name: UD Indonesian-GSD r2.19 (test)
    metrics:
    - type: uas
      value: 0.8427
      name: UAS
    - type: las
      value: 0.7540
      name: LAS
  - task:
      type: token-classification
      name: Sentence segmentation
    dataset:
      type: universal_dependencies
      name: UD Indonesian-GSD r2.19 (test)
    metrics:
    - type: f1
      value: 0.8842
      name: Sentence F1
  - task:
      type: token-classification
      name: Tokenization
    dataset:
      type: universal_dependencies
      name: UD Indonesian-CSUI r2.19 (test)
    metrics:
    - type: f1
      value: 0.9899
      name: Token F1
  - task:
      type: token-classification
      name: POS (UPOS)
    dataset:
      type: universal_dependencies
      name: UD Indonesian-CSUI r2.19 (test)
    metrics:
    - type: accuracy
      value: 0.9455
      name: UPOS accuracy
  - task:
      type: token-classification
      name: Morphological features
    dataset:
      type: universal_dependencies
      name: UD Indonesian-CSUI r2.19 (test)
    metrics:
    - type: accuracy
      value: 0.9459
      name: Feats accuracy
  - task:
      type: token-classification
      name: Lemmatization
    dataset:
      type: universal_dependencies
      name: UD Indonesian-CSUI r2.19 (test)
    metrics:
    - type: accuracy
      value: 0.9256
      name: Lemma accuracy
    - type: accuracy
      value: 0.9683
      name: Lemma accuracy (case-insensitive)
  - task:
      type: token-classification
      name: Dependency parsing
    dataset:
      type: universal_dependencies
      name: UD Indonesian-CSUI r2.19 (test)
    metrics:
    - type: uas
      value: 0.7885
      name: UAS
    - type: las
      value: 0.6889
      name: LAS
  - task:
      type: token-classification
      name: Sentence segmentation
    dataset:
      type: universal_dependencies
      name: UD Indonesian-CSUI r2.19 (test)
    metrics:
    - type: f1
      value: 0.8544
      name: Sentence F1
  - task:
      type: token-classification
      name: Tokenization
    dataset:
      type: universal_dependencies
      name: UD Indonesian-PUD r2.19 (test)
    metrics:
    - type: f1
      value: 0.9943
      name: Token F1
  - task:
      type: token-classification
      name: POS (UPOS)
    dataset:
      type: universal_dependencies
      name: UD Indonesian-PUD r2.19 (test)
    metrics:
    - type: accuracy
      value: 0.9316
      name: UPOS accuracy
  - task:
      type: token-classification
      name: Morphological features
    dataset:
      type: universal_dependencies
      name: UD Indonesian-PUD r2.19 (test)
    metrics:
    - type: accuracy
      value: 0.9123
      name: Feats accuracy
  - task:
      type: token-classification
      name: Lemmatization
    dataset:
      type: universal_dependencies
      name: UD Indonesian-PUD r2.19 (test)
    metrics:
    - type: accuracy
      value: 0.9043
      name: Lemma accuracy
    - type: accuracy
      value: 0.9209
      name: Lemma accuracy (case-insensitive)
  - task:
      type: token-classification
      name: Dependency parsing
    dataset:
      type: universal_dependencies
      name: UD Indonesian-PUD r2.19 (test)
    metrics:
    - type: uas
      value: 0.8179
      name: UAS
    - type: las
      value: 0.6682
      name: LAS
  - task:
      type: token-classification
      name: Sentence segmentation
    dataset:
      type: universal_dependencies
      name: UD Indonesian-PUD r2.19 (test)
    metrics:
    - type: f1
      value: 0.9079
      name: Sentence F1
  - task:
      type: token-classification
      name: NER (PERSON/ORG/PLACE)
    dataset:
      type: indolem/nerui
      name: NER UI (IndoLEM, fold 01 test)
    metrics:
    - type: precision
      value: 0.8611
      name: NER precision
    - type: recall
      value: 0.8093
      name: NER recall
    - type: f1
      value: 0.8344
      name: NER F1
  - task:
      type: token-classification
      name: NER (PERSON/ORG/PLACE)
    dataset:
      type: indolem/nerugm
      name: NER UGM (IndoLEM, fold 01 test)
    metrics:
    - type: precision
      value: 0.7326
      name: NER precision
    - type: recall
      value: 0.7956
      name: NER recall
    - type: f1
      value: 0.7628
      name: NER F1
  - task:
      type: token-classification
      name: NER (PERSON/ORG/PLACE)
    dataset:
      type: indonlp/indonlu-nergrit
      name: NERGRIT (IndoNLU test)
    metrics:
    - type: precision
      value: 0.6683
      name: NER precision
    - type: recall
      value: 0.6003
      name: NER recall
    - type: f1
      value: 0.6325
      name: NER F1
  - task:
      type: token-classification
      name: NER (PERSON/ORG/PLACE)
    dataset:
      type: ialfina/ner-dataset-modified-dee
      name: Luthfi et al. (2014) Wikipedia gold standard
    metrics:
    - type: precision
      value: 0.7563
      name: NER precision
    - type: recall
      value: 0.6476
      name: NER recall
    - type: f1
      value: 0.6977
      name: NER F1
  - task:
      type: token-classification
      name: NER (PERSON/ORG/PLACE)
    dataset:
      type: indonlp/indonlu-nerp
      name: NERP (IndoNLU test, truecased)
    metrics:
    - type: precision
      value: 0.7076
      name: NER precision
    - type: recall
      value: 0.7479
      name: NER recall
    - type: f1
      value: 0.7272
      name: NER F1
  - task:
      type: token-classification
      name: NER, 18 OntoNotes labels (Claude-annotated test set, not human-verified)
    dataset:
      type: ner18-test
      name: 'NER-18 test: UD Indonesian-GSD and -CSUI r2.19 test sentences (931), annotated by Claude, not human-verified'
    metrics:
    - type: precision
      value: 0.6908
      name: NER precision, all labels
    - type: recall
      value: 0.6273
      name: NER recall, all labels
    - type: f1
      value: 0.6575
      name: NER F1, all labels
    - type: f1
      value: 0.6571
      name: PERSON F1
    - type: f1
      value: 0.3415
      name: NORP F1
    - type: f1
      value: 0.4694
      name: FAC F1
    - type: f1
      value: 0.5642
      name: ORG F1
    - type: f1
      value: 0.6856
      name: GPE F1
    - type: f1
      value: 0.4944
      name: LOC F1
    - type: f1
      value: 0.2222
      name: PRODUCT F1
    - type: f1
      value: 0.2187
      name: EVENT F1
    - type: f1
      value: 0.1687
      name: WORK_OF_ART F1
    - type: f1
      value: 0.1905
      name: LAW F1
    - type: f1
      value: 0.3636
      name: LANGUAGE F1
    - type: f1
      value: 0.7521
      name: DATE F1
    - type: f1
      value: 0.4444
      name: TIME F1
    - type: f1
      value: 0.9191
      name: PERCENT F1
    - type: f1
      value: 0.8167
      name: MONEY F1
    - type: f1
      value: 0.5714
      name: QUANTITY F1
    - type: f1
      value: 0.7833
      name: ORDINAL F1
    - type: f1
      value: 0.7571
      name: CARDINAL F1
  - task:
      type: token-classification
      name: NER, 18 OntoNotes labels (silver dev, not a test set)
    dataset:
      type: silver-dev
      name: 'Silver dev set (1,362 sentences): gold PERSON/ORG/place spans plus rule and LLM labels, not human-annotated'
    metrics:
    - type: precision
      value: 0.8126
      name: NER precision, all labels (silver)
    - type: recall
      value: 0.8034
      name: NER recall, all labels (silver)
    - type: f1
      value: 0.8080
      name: NER F1, all labels (silver)
    - type: f1
      value: 0.7982
      name: PERSON F1 (silver)
    - type: f1
      value: 0.8750
      name: NORP F1 (silver)
    - type: f1
      value: 0.7527
      name: FAC F1 (silver)
    - type: f1
      value: 0.7230
      name: ORG F1 (silver)
    - type: f1
      value: 0.8614
      name: GPE F1 (silver)
    - type: f1
      value: 0.8132
      name: LOC F1 (silver)
    - type: f1
      value: 0.4976
      name: PRODUCT F1 (silver)
    - type: f1
      value: 0.3962
      name: EVENT F1 (silver)
    - type: f1
      value: 0.5532
      name: WORK_OF_ART F1 (silver)
    - type: f1
      value: 1.0000
      name: LAW F1 (silver)
    - type: f1
      value: 1.0000
      name: LANGUAGE F1 (silver)
    - type: f1
      value: 0.9295
      name: DATE F1 (silver)
    - type: f1
      value: 0.9630
      name: TIME F1 (silver)
    - type: f1
      value: 0.9796
      name: PERCENT F1 (silver)
    - type: f1
      value: 0.9189
      name: MONEY F1 (silver)
    - type: f1
      value: 0.9492
      name: QUANTITY F1 (silver)
    - type: f1
      value: 0.9149
      name: ORDINAL F1 (silver)
    - type: f1
      value: 0.9118
      name: CARDINAL F1 (silver)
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
| Version | 0.4.1 (replaces 0.4.0) |
| spaCy | ≥ 3.8, < 3.9 |
| Size | 14.0 MB wheel |
| Speed | ~17k words/s on an Apple M3 Pro CPU |

## Install and use

```bash
pip install https://huggingface.co/firqaaa/id_core_news_sm/resolve/main/id_core_news_sm-0.4.1-py3-none-any.whl
```

Earlier wheels are still in this repo: `id_core_news_sm-0.4.0-py3-none-any.whl`, `id_core_news_sm-0.3.0-py3-none-any.whl` and `id_core_news_sm-0.2.0-py3-none-any.whl`.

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

The wheel bundles the custom components: the tokenizer (`id_ud_tokenizer.v1`), the lemma fallback (`id_lemma_fallback`) and the rule entity component (`id_rule_ner`). To load the files in this repo directly instead of the wheel, import `id_tokenizer.py`, `id_lemma.py` and `id_rules.py` first.

## What it does

| Component | Notes |
|---|---|
| `tok2vec` | Pretrained with `spacy pretrain` (character objective) on Indonesian Wikipedia plus a truecased sample of Indo4B, then trained with each component. |
| Tokenizer | UD-style segmentation. Clitics are split off (`bukunya` → `buku nya`, `apakah` → `apa kah`) only when a word list confirms the rest is a word, so `hanya` and `punya` stay whole. Hyphenated words stay whole (`anak-anak`, `ke-3`, `1990-an`). |
| `morphologizer` | UPOS + UD features (not XPOS: the UD Indonesian treebanks use different XPOS tagsets). |
| `trainable_lemmatizer` | UD Indonesian lemmas, with affixes stripped (`meresmikan` → `resmi`). |
| `id_lemma_fallback` | For words not seen in training: spaCy's Indonesian lemma lookup table, reduplication (`anjing-anjing` → `anjing`) and a verb affix stripper checked against a root list. For all words: full reduplications get the lemma of their half (`toko-toko` → `toko`) unless training keeps them whole. Sets one casing convention: proper-noun lemmas keep their case (`Jakarta`), all others are lowercase. |
| `parser` | UD dependency relations; also sets sentence boundaries. |
| `ner` | All 18 OntoNotes labels: PERSON, NORP, FAC, ORG, GPE, LOC, PRODUCT, EVENT, WORK_OF_ART, LAW, LANGUAGE, DATE, TIME, PERCENT, MONEY, QUANTITY, ORDINAL, CARDINAL. |
| `id_rule_ner` | Rules for dates, times, money, percentages, quantities, ordinals, numbers, laws (`UU No. 11 Tahun 2008`), NORP, LANGUAGE, EVENT and WORK_OF_ART. It fills gaps left by `ner`, and fixes split date, number and law spans; it never overrides names. |

## Results

All scores are in % on frozen test sets that were never used for training or model selection. Evaluation is on raw text, so the pipeline's own tokenizer is included, which is how `en_core_web_sm` is reported.

**Tagging, lemmas and parsing** (UD r2.19 test sets):

| Test set | Token F | UPOS | Feats | Lemma | Lemma (case-insensitive) | UAS | LAS | Sentence F |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| GSD | 99.64 | 93.30 | 94.32 | 80.40 | 97.92 | 84.27 | 75.40 | 88.42 |
| CSUI | 98.99 | 94.55 | 94.59 | 92.56 | 96.83 | 78.85 | 68.89 | 85.44 |
| PUD | 99.43 | 93.16 | 91.23 | 90.43 | 92.09 | 81.79 | 66.82 | 90.79 |

These are the released pipeline's scores. **Lemma casing differs between treebanks.** GSD lowercases every lemma; CSUI and PUD keep the case of proper nouns, as this pipeline does. So GSD's case-sensitive lemma score is low for reasons of convention only. The case-insensitive column measures the lemmatization itself. Over 3 seeds, compared with 0.3.0's recipe, case-insensitive lemma accuracy is up +0.7 (GSD), +0.6 (CSUI) and +1.4 (PUD), and PUD's case-sensitive score rose from 80.0 to 90.1. 0.4.1's reduplication rule adds +0.3 (GSD), +0.1 (CSUI) and +0.3 (PUD) case-insensitive. Against 0.2.0's recipe, LAS is up about +1 on average.

For comparison, `en_core_web_sm` 3.8 reports LAS 89.9 on OntoNotes. It has about 13 times more training data than the ~116k words of UD Indonesian.

**NER on existing Indonesian test sets.** These annotate only persons, organisations and places, so GPE, LOC and FAC are scored together as PLACE, and other labels are ignored:

| Test set | F1 |
|---|---:|
| NER UI (IndoLEM, fold 01) | 83.44 |
| NER UGM (IndoLEM, fold 01) | 76.28 |
| NERGRIT (IndoNLU) | 63.25 |
| Luthfi et al. (2014) Wikipedia gold | 69.77 |
| NERP (IndoNLU), truecased | 72.72 |

Single-run NER scores vary by about ±1–2 F. Over 3 seeds the recipe averages NER UI 83.18, NER UGM 76.55, NERGRIT 65.38, Luthfi 69.32 and NERP 73.56.

**All 18 labels: the NER-18 test set.** 931 sentences from the UD Indonesian-GSD and -CSUI test sets, 2,675 entities. **It was annotated by Claude (Anthropic's model), not by humans**: independent first passes, a blind second pass on 200 sentences (exact-match agreement 0.963), and a review of every sentence against the guideline. No human has verified it yet, so read these as provisional.

| | F1 |
|---|---:|
| **All labels** | **65.75** (precision 69.08, recall 62.73; 3 seeds of this recipe: 65.09 ± 0.58) |
| PERCENT, MONEY, ORDINAL, CARDINAL, DATE | 91.9, 81.7, 78.3, 75.7, 75.2 |
| GPE, PERSON, ORG | 68.6, 65.7, 56.4 |
| QUANTITY, LOC, FAC, TIME | 57.1, 49.4, 46.9, 44.4 |
| LANGUAGE, NORP, PRODUCT, EVENT, LAW, WORK_OF_ART | 36.4, 34.1, 22.2, 21.9, 19.0, 16.9: **unreliable** |

LANGUAGE, LAW and TIME have fewer than 20 mentions each.

**Silver dev set** (development only, listed separately in the evaluation results). It has gold person, organisation and place spans plus rule and LLM labels, made the same way as the training data. It scored this pipeline at 80.8 overall, 15 points above the NER-18 test, and overstated the rare labels most (LAW and LANGUAGE 100, NORP 88). Don't read its numbers as accuracy.

## Training data and licences

| Data | Used for | Licence |
|---|---|---|
| UD Indonesian-GSD and -CSUI r2.19 (train) | Tokenizer word list, tagging, lemmas, parsing | CC BY-SA 4.0 |
| IDN Tagged Corpus (Dinakaramani et al. 2014), mapped to UPOS | Extra POS data | **CC BY-NC-SA 4.0** |
| NERGRIT, NERP (IndoNLU); NER UI, NER UGM (IndoLEM) | NER (NERP truecased) | Not stated by the authors |
| Wikidata place names | Splitting PLACE into GPE / LOC / FAC in the training data | CC0 |
| spaCy lookup tables (`spacy-lookups-data`) | Tokenizer word list; lemma fallback (Indonesian lemma lookup table) | MIT |
| Indonesian Wikipedia, 2023-11-01 dump (105M words, filtered) | tok2vec pretraining (raw text, no labels) | CC BY-SA 3.0 / GFDL |
| Indo4B (IndoNLU): 99M words sampled from web, news and subtitle text, truecased | tok2vec pretraining (raw text, no labels) | Stated CC0 by SEACrowd; the texts themselves are third-party |
| Qwen3 8B (local, via Ollama) | Classified ~3,000 span types already marked in NERP as ORG / PRODUCT / EVENT / WORK_OF_ART / DATE | Labels only; no model text is in the pipeline |

Test sentences from every frozen test set were removed from all training data, including the pretraining text.

## Limitations

- **ORG is the weakest of the frequent labels** (56 F on the NER-18 test). PRODUCT, EVENT, WORK_OF_ART, LAW and NORP come from rules and LLM-classified spans and score under 35 F: don't rely on them.
- Merging GPE, LOC and FAC back into one place label costs some place recall compared with a single PLACE label. 15–30% of training place mentions could not be typed, so they were left out of training.
- **Mostly formal written Indonesian** (news, Wikipedia). Expect lower accuracy on social media, informal or regional-language text.
- The two UD treebanks segment some words differently (e.g. hyphenated ranges, `Tbk.`); the tokenizer follows GSD.

## Changes in 0.4.1

- `id_lemma_fallback` now also lemmatizes full reduplications seen in training (`toko-toko` → `toko`, `hak-hak` → `hak`), which the trained lemmatizer often left whole. Forms that training lemmatizes whole more often than as the half are kept.
- Case-insensitive lemma accuracy +0.28 (GSD), +0.09 (CSUI) and +0.34 (PUD), the same on each of 3 seeds. All other scores, including NER, are identical to 0.4.0.

## Changes in 0.4.0

- Lemma casing follows one convention (UD/spaCy style): proper nouns keep their case, everything else is lowercase. The training lemmas were rewritten to it, because GSD and CSUI disagree.
- New `id_lemma_fallback` for words not seen in training: lookup table, reduplication, and a verb affix stripper.
- Case-insensitive lemma accuracy is up on all three UD test sets (+0.6 to +1.4 over 3 seeds); PUD's lemma score is up from 80 to 90. GSD's case-sensitive lemma score drops (to ~80) because its gold lemmas are all lowercase.
- NER is unchanged from 0.3.0.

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

The full code, data pipeline and reports are in the project repository under `id-core-web-sm/`: the data inventory, conventions, NER guideline, phase reports, the 3-seed noise study (docs/07), the pretraining report (docs/08) and the lemmatizer report (docs/09).

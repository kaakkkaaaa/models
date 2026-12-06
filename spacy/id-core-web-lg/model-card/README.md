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
- name: id_core_web_lg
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
      value: 0.9347
      name: UPOS accuracy
  - task:
      type: token-classification
      name: Morphological features
    dataset:
      type: universal_dependencies
      name: UD Indonesian-GSD r2.19 (test)
    metrics:
    - type: accuracy
      value: 0.9468
      name: Feats accuracy
  - task:
      type: token-classification
      name: Lemmatization
    dataset:
      type: universal_dependencies
      name: UD Indonesian-GSD r2.19 (test)
    metrics:
    - type: accuracy
      value: 0.8066
      name: Lemma accuracy
    - type: accuracy
      value: 0.9807
      name: Lemma accuracy (case-insensitive)
  - task:
      type: token-classification
      name: Dependency parsing
    dataset:
      type: universal_dependencies
      name: UD Indonesian-GSD r2.19 (test)
    metrics:
    - type: uas
      value: 0.8479
      name: UAS
    - type: las
      value: 0.7611
      name: LAS
  - task:
      type: token-classification
      name: Sentence segmentation
    dataset:
      type: universal_dependencies
      name: UD Indonesian-GSD r2.19 (test)
    metrics:
    - type: f1
      value: 0.8751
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
      value: 0.9441
      name: UPOS accuracy
  - task:
      type: token-classification
      name: Morphological features
    dataset:
      type: universal_dependencies
      name: UD Indonesian-CSUI r2.19 (test)
    metrics:
    - type: accuracy
      value: 0.9456
      name: Feats accuracy
  - task:
      type: token-classification
      name: Lemmatization
    dataset:
      type: universal_dependencies
      name: UD Indonesian-CSUI r2.19 (test)
    metrics:
    - type: accuracy
      value: 0.9280
      name: Lemma accuracy
    - type: accuracy
      value: 0.9710
      name: Lemma accuracy (case-insensitive)
  - task:
      type: token-classification
      name: Dependency parsing
    dataset:
      type: universal_dependencies
      name: UD Indonesian-CSUI r2.19 (test)
    metrics:
    - type: uas
      value: 0.8065
      name: UAS
    - type: las
      value: 0.7121
      name: LAS
  - task:
      type: token-classification
      name: Sentence segmentation
    dataset:
      type: universal_dependencies
      name: UD Indonesian-CSUI r2.19 (test)
    metrics:
    - type: f1
      value: 0.8760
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
      value: 0.9351
      name: UPOS accuracy
  - task:
      type: token-classification
      name: Morphological features
    dataset:
      type: universal_dependencies
      name: UD Indonesian-PUD r2.19 (test)
    metrics:
    - type: accuracy
      value: 0.9133
      name: Feats accuracy
  - task:
      type: token-classification
      name: Lemmatization
    dataset:
      type: universal_dependencies
      name: UD Indonesian-PUD r2.19 (test)
    metrics:
    - type: accuracy
      value: 0.9074
      name: Lemma accuracy
    - type: accuracy
      value: 0.9233
      name: Lemma accuracy (case-insensitive)
  - task:
      type: token-classification
      name: Dependency parsing
    dataset:
      type: universal_dependencies
      name: UD Indonesian-PUD r2.19 (test)
    metrics:
    - type: uas
      value: 0.8183
      name: UAS
    - type: las
      value: 0.6668
      name: LAS
  - task:
      type: token-classification
      name: Sentence segmentation
    dataset:
      type: universal_dependencies
      name: UD Indonesian-PUD r2.19 (test)
    metrics:
    - type: f1
      value: 0.9196
      name: Sentence F1
  - task:
      type: token-classification
      name: NER (PERSON/ORG/PLACE)
    dataset:
      type: indolem/nerui
      name: NER UI (IndoLEM, fold 01 test)
    metrics:
    - type: precision
      value: 0.9146
      name: NER precision
    - type: recall
      value: 0.8435
      name: NER recall
    - type: f1
      value: 0.8776
      name: NER F1
  - task:
      type: token-classification
      name: NER (PERSON/ORG/PLACE)
    dataset:
      type: indolem/nerugm
      name: NER UGM (IndoLEM, fold 01 test)
    metrics:
    - type: precision
      value: 0.7473
      name: NER precision
    - type: recall
      value: 0.8104
      name: NER recall
    - type: f1
      value: 0.7775
      name: NER F1
  - task:
      type: token-classification
      name: NER (PERSON/ORG/PLACE)
    dataset:
      type: indonlp/indonlu-nergrit
      name: NERGRIT (IndoNLU test)
    metrics:
    - type: precision
      value: 0.7150
      name: NER precision
    - type: recall
      value: 0.6453
      name: NER recall
    - type: f1
      value: 0.6784
      name: NER F1
  - task:
      type: token-classification
      name: NER (PERSON/ORG/PLACE)
    dataset:
      type: ialfina/ner-dataset-modified-dee
      name: Luthfi et al. (2014) Wikipedia gold standard
    metrics:
    - type: precision
      value: 0.8356
      name: NER precision
    - type: recall
      value: 0.7167
      name: NER recall
    - type: f1
      value: 0.7716
      name: NER F1
  - task:
      type: token-classification
      name: NER (PERSON/ORG/PLACE)
    dataset:
      type: indonlp/indonlu-nerp
      name: NERP (IndoNLU test, truecased)
    metrics:
    - type: precision
      value: 0.7455
      name: NER precision
    - type: recall
      value: 0.8056
      name: NER recall
    - type: f1
      value: 0.7744
      name: NER F1
  - task:
      type: token-classification
      name: NER, 18 OntoNotes labels (LLM-annotated test set, not human-verified)
    dataset:
      type: ner18-test
      name: 'NER-18 test: UD Indonesian-GSD and -CSUI r2.19 test sentences (931), annotated by an LLM, not human-verified'
    metrics:
    - type: precision
      value: 0.8330
      name: NER precision, all labels
    - type: recall
      value: 0.7925
      name: NER recall, all labels
    - type: f1
      value: 0.8123
      name: NER F1, all labels
    - type: f1
      value: 0.8537
      name: PERSON F1
    - type: f1
      value: 0.6000
      name: NORP F1
    - type: f1
      value: 0.6226
      name: FAC F1
    - type: f1
      value: 0.7282
      name: ORG F1
    - type: f1
      value: 0.8599
      name: GPE F1
    - type: f1
      value: 0.6452
      name: LOC F1
    - type: f1
      value: 0.4176
      name: PRODUCT F1
    - type: f1
      value: 0.4839
      name: EVENT F1
    - type: f1
      value: 0.4486
      name: WORK_OF_ART F1
    - type: f1
      value: 0.3704
      name: LAW F1
    - type: f1
      value: 0.7647
      name: LANGUAGE F1
    - type: f1
      value: 0.8605
      name: DATE F1
    - type: f1
      value: 0.6667
      name: TIME F1
    - type: f1
      value: 0.9854
      name: PERCENT F1
    - type: f1
      value: 0.9388
      name: MONEY F1
    - type: f1
      value: 0.8542
      name: QUANTITY F1
    - type: f1
      value: 0.9400
      name: ORDINAL F1
    - type: f1
      value: 0.8662
      name: CARDINAL F1
  - task:
      type: token-classification
      name: NER, 18 OntoNotes labels (LLM-annotated test set, not human-verified)
    dataset:
      type: ner18-test-pud
      name: 'NER-18 test, batch 3: UD Indonesian-PUD r2.19 test sentences (1,000, translated), annotated by an LLM, not human-verified'
    metrics:
    - type: precision
      value: 0.7914
      name: NER precision, all labels
    - type: recall
      value: 0.7429
      name: NER recall, all labels
    - type: f1
      value: 0.7664
      name: NER F1, all labels
    - type: f1
      value: 0.8528
      name: PERSON F1
    - type: f1
      value: 0.5621
      name: NORP F1
    - type: f1
      value: 0.3922
      name: FAC F1
    - type: f1
      value: 0.5867
      name: ORG F1
    - type: f1
      value: 0.8081
      name: GPE F1
    - type: f1
      value: 0.6667
      name: LOC F1
    - type: f1
      value: 0.2909
      name: PRODUCT F1
    - type: f1
      value: 0.6753
      name: EVENT F1
    - type: f1
      value: 0.4500
      name: WORK_OF_ART F1
    - type: f1
      value: 0.9474
      name: LAW F1
    - type: f1
      value: 0.3871
      name: LANGUAGE F1
    - type: f1
      value: 0.8345
      name: DATE F1
    - type: f1
      value: 0.7619
      name: TIME F1
    - type: f1
      value: 0.9091
      name: PERCENT F1
    - type: f1
      value: 0.7600
      name: MONEY F1
    - type: f1
      value: 0.7273
      name: QUANTITY F1
    - type: f1
      value: 0.8409
      name: ORDINAL F1
    - type: f1
      value: 0.8824
      name: CARDINAL F1
  - task:
      type: token-classification
      name: NER, 18 OntoNotes labels (silver dev, not a test set)
    dataset:
      type: silver-dev
      name: 'Silver dev set (1,362 sentences): gold PERSON/ORG/place spans plus rule and LLM labels, not human-annotated'
    metrics:
    - type: precision
      value: 0.7882
      name: NER precision, all labels (silver)
    - type: recall
      value: 0.7906
      name: NER recall, all labels (silver)
    - type: f1
      value: 0.7894
      name: NER F1, all labels (silver)
    - type: f1
      value: 0.8484
      name: PERSON F1 (silver)
    - type: f1
      value: 0.6500
      name: NORP F1 (silver)
    - type: f1
      value: 0.7150
      name: FAC F1 (silver)
    - type: f1
      value: 0.7195
      name: ORG F1 (silver)
    - type: f1
      value: 0.8598
      name: GPE F1 (silver)
    - type: f1
      value: 0.7619
      name: LOC F1 (silver)
    - type: f1
      value: 0.4750
      name: PRODUCT F1 (silver)
    - type: f1
      value: 0.4623
      name: EVENT F1 (silver)
    - type: f1
      value: 0.3784
      name: WORK_OF_ART F1 (silver)
    - type: f1
      value: 0.5833
      name: LAW F1 (silver)
    - type: f1
      value: 0.2000
      name: LANGUAGE F1 (silver)
    - type: f1
      value: 0.8283
      name: DATE F1 (silver)
    - type: f1
      value: 0.9367
      name: TIME F1 (silver)
    - type: f1
      value: 0.8571
      name: PERCENT F1 (silver)
    - type: f1
      value: 0.8219
      name: MONEY F1 (silver)
    - type: f1
      value: 0.6984
      name: QUANTITY F1 (silver)
    - type: f1
      value: 0.8889
      name: ORDINAL F1 (silver)
    - type: f1
      value: 0.8459
      name: CARDINAL F1 (silver)
---

# id_core_web_lg

A large Indonesian spaCy pipeline, built the way `en_core_web_lg` relates to `en_core_web_md`: the same components and training data as [`id_core_web_md`](https://huggingface.co/firqaaa/id_core_web_md) 0.2.0, but with **a word vector for each of the 500,000 most frequent words** instead of 20,000 shared vectors. Over the md model, NER improves on both 18-label test sets and on the human-annotated test sets on average (+1.5 F over 3 seeds); tagging and parsing are about the same. Its wheel is 9 times larger. CPU-only, about 16k words/s.

Components:
- a tokenizer that follows Universal Dependencies word segmentation;
- a morphologizer (UPOS + morphological features);
- a lemmatizer and a dependency parser;
- named entity recognition with the 18 OntoNotes labels;
- a sentence segmenter, included but disabled, as in English. The parser sets sentence boundaries.

> **Research use only.** Training data includes the IDN Tagged Corpus (CC BY-NC-SA 4.0). This model is licensed CC BY-NC-SA 4.0 and must not be used commercially. Several of the NER training sets have no stated licence ([details](#training-data-and-licences)).

| Feature | Description |
|---|---|
| **Name** | `id_core_web_lg` |
| **Version** | `0.1.1` |
| **spaCy** | `>=3.8.18,<3.9.0` |
| **Default Pipeline** | `tok2vec`, `morphologizer`, `trainable_lemmatizer`, `id_lemma_fallback`, `parser`, `ner`, `id_rule_ner` |
| **Components** | `tok2vec`, `morphologizer`, `trainable_lemmatizer`, `id_lemma_fallback`, `parser`, `ner`, `id_rule_ner`, `senter` |
| **Vectors** | 500000 keys, 500000 unique vectors (300 dimensions) |
| **Sources** | [UD Indonesian-GSD r2.19](https://github.com/UniversalDependencies/UD_Indonesian-GSD): CC BY-SA 4.0<br>[UD Indonesian-CSUI r2.19](https://github.com/UniversalDependencies/UD_Indonesian-CSUI): CC BY-SA 4.0<br>[NERGRIT (IndoNLU)](https://github.com/IndoNLP/indonlu): not stated<br>[NERP (IndoNLU), truecased](https://github.com/IndoNLP/indonlu): not stated<br>[NER UI / NER UGM (IndoLEM)](https://github.com/indolem/indolem): not stated<br>[Wikidata place names](https://www.wikidata.org): CC0<br>[spacy-lookups-data id lemma table](https://github.com/explosion/spacy-lookups-data): MIT<br>[IDN Tagged Corpus (Dinakaramani et al. 2014), POS only](https://github.com/famrashel/idn-tagged-corpus): CC BY-NC-SA 4.0<br>UD Indonesian-GSD and -CSUI train sentences, 18-label NER annotated by an LLM, not human-verified (0.5.0: 2,000; 0.6.0: 4,675): CC BY-SA 4.0<br>Indonesian Wikipedia sentences (2,000) picked for rare labels, 18-label NER annotated by an LLM, not human-verified: CC BY-SA 3.0 / 4.0<br>[fastText Indonesian word vectors cc.id.300 (Grave et al. 2018; Common Crawl + Wikipedia), 500,000 most frequent words, not pruned](https://fasttext.cc/docs/en/crawl-vectors.html): CC BY-SA 3.0<br>[Indonesian Wikipedia 2023-11-01 (tok2vec pretraining text)](https://dumps.wikimedia.org/idwiki/): CC BY-SA 3.0 / GFDL<br>[Indo4B sample, truecased (tok2vec pretraining text)](https://github.com/IndoNLP/indonlu): stated CC0 by SEACrowd; contents are third-party web, news and subtitle text |
| **License** | CC BY-NC-SA 4.0: research only (IDN Tagged Corpus is non-commercial); NER data licences unconfirmed |
| **Author** | [firqaaa](https://huggingface.co/firqaaa) |
| **Size** | 324 MB wheel, 605 MB installed (`id_core_web_md`: 35.0 MB; `id_core_web_sm`: 14.0 MB) |
| **Speed** | ~16k words/s on an Apple M3 Pro CPU, about the same as the md and small models |

## Install and use

```bash
pip install https://huggingface.co/firqaaa/id_core_web_lg/resolve/main/id_core_web_lg-0.1.1-py3-none-any.whl
```

Earlier wheels are still in this repo: `id_core_web_lg-0.1.0-py3-none-any.whl`.

**Renamed on 2026-12-04** from `id_core_news_lg` to `id_core_web_lg`, to match the `en_core_web_*` models it follows. The models are unchanged. The old wheels (`id_core_news_lg-*-py3-none-any.whl`) are still in this repo, and the old repo address redirects here, so existing install links and `spacy.load("id_core_news_lg")` keep working.

The smaller models are [`id_core_web_md`](https://huggingface.co/firqaaa/id_core_web_md) (20,000 vectors) and [`id_core_web_sm`](https://huggingface.co/firqaaa/id_core_web_sm) (no vectors). Their tokenizer, lemma fallback and rules are the same; this model's components are trained with its own vectors, from a tok2vec pretrained with them.

```python
import spacy

nlp = spacy.load("id_core_web_lg")
doc = nlp("Susi Susanti meraih medali emas Olimpiade Barcelona 1992 untuk Indonesia. "
          "Bandara Internasional Yogyakarta di Kabupaten Kulon Progo diresmikan pada 28 Agustus 2020 "
          "dengan biaya Rp 11 triliun.")

print([(e.text, e.label_) for e in doc.ents])
# [('Susi Susanti', 'PERSON'), ('Olimpiade Barcelona 1992', 'EVENT'), ('Indonesia', 'GPE'),
#  ('Bandara Internasional Yogyakarta', 'FAC'), ('Kabupaten Kulon Progo', 'GPE'),
#  ('28 Agustus 2020', 'DATE'), ('Rp 11 triliun', 'MONEY')]
print([(t.text, t.pos_, t.lemma_, t.dep_) for t in doc][:3])
# [('Susi', 'PROPN', 'Susi', 'nsubj'), ('Susanti', 'PROPN', 'Susanti', 'flat:name'), ('meraih', 'VERB', 'raih', 'ROOT')]
```

The wheel bundles the custom components: the tokenizer (`id_ud_tokenizer.v1`), the lemma fallback (`id_lemma_fallback`) and the rule entity component (`id_rule_ner`). To load the files in this repo directly instead of the wheel, import `id_tokenizer.py`, `id_lemma.py` and `id_rules.py` first.

## What it does

| Component | Notes |
|---|---|
| `tok2vec` | Takes the word vectors as an extra input. Pretrained with them, with `spacy pretrain` (character objective), on Indonesian Wikipedia plus a truecased sample of Indo4B, then trained with each component. |
| Tokenizer | UD-style segmentation. Clitics are split off (`bukunya` → `buku nya`, `apakah` → `apa kah`) only when a word list confirms the rest is a word, so `hanya` and `punya` stay whole. Hyphenated words stay whole (`anak-anak`, `ke-3`, `1990-an`). |
| `morphologizer` | UPOS + UD features (not XPOS: the UD Indonesian treebanks use different XPOS tagsets). |
| `trainable_lemmatizer` | UD Indonesian lemmas, with affixes stripped (`meresmikan` → `resmi`). |
| `id_lemma_fallback` | For words not seen in training: spaCy's Indonesian lemma lookup table, reduplication (`anjing-anjing` → `anjing`) and a verb affix stripper checked against a root list. For all words: full reduplications get the lemma of their half (`toko-toko` → `toko`) unless training keeps them whole. Sets one casing convention: proper-noun lemmas keep their case (`Jakarta`), all others are lowercase. |
| `parser` | UD dependency relations; also sets sentence boundaries. |
| Word vectors | 500,000 × 300 fastText vectors (`cc.id.300`, trained on Common Crawl and Wikipedia), one for each of the 500,000 most frequent words, not pruned (like `en_core_web_lg`). Every component uses them; `token.vector` and `doc.similarity()` do too. |
| `ner` | All 18 OntoNotes labels: PERSON, NORP, FAC, ORG, GPE, LOC, PRODUCT, EVENT, WORK_OF_ART, LAW, LANGUAGE, DATE, TIME, PERCENT, MONEY, QUANTITY, ORDINAL, CARDINAL. |
| `id_rule_ner` | Rules for dates, times, money, percentages, quantities, ordinals, numbers, laws (`UU No. 11 Tahun 2008`), NORP, LANGUAGE, EVENT and WORK_OF_ART. It fills gaps left by `ner`, and fixes split date, number and law spans; it never overrides names. |

## Results

All scores are in % on frozen test sets that were never used for training or model selection (the vector table size was chosen on GSD dev, an LLM-annotated NER dev set and the human-annotated dev splits of the NER sets below). Evaluation is on raw text, so the pipeline's own tokenizer is included, which is how `en_core_web_sm` is reported.

**Tagging, lemmas and parsing** (UD r2.19 test sets):

| Test set | Token F | UPOS | Feats | Lemma | Lemma (case-insensitive) | UAS | LAS | Sentence F |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| GSD | 99.64 | 93.47 | 94.68 | 80.66 | 98.07 | 84.79 | 76.11 | 87.51 |
| CSUI | 98.99 | 94.41 | 94.56 | 92.80 | 97.10 | 80.65 | 71.21 | 87.60 |
| PUD | 99.43 | 93.51 | 91.33 | 90.74 | 92.33 | 81.83 | 66.68 | 91.96 |

These are the released pipeline's scores. **Lemma casing differs between treebanks.** GSD lowercases every lemma; CSUI and PUD keep the case of proper nouns, as this pipeline does, so GSD's case-sensitive lemma score is low for reasons of convention only. Over 3 seeds against `id_core_web_md` 0.2.0's recipe: UPOS +0.1 to +0.3, LAS −0.35 (GSD), +1.10 (CSUI) and −0.60 (PUD), sentence F +1.1 (GSD), −0.5 (CSUI) and −1.6 (PUD). These differences are about the size of the seed-to-seed spread, so read parsing as unchanged.

For comparison, `en_core_web_sm` 3.8 reports LAS 89.9 on OntoNotes. It has about 13 times more training data than the ~116k words of UD Indonesian.

**NER on existing Indonesian test sets.** These annotate only persons, organisations and places, so GPE, LOC and FAC are scored together as PLACE, and other labels are ignored:

| Test set | F1 | 3 seeds | `id_core_web_md` 0.2.0, 3 seeds |
|---|---:|---:|---:|
| NER UI (IndoLEM, fold 01) | 87.76 | 87.90 | 87.46 |
| NER UGM (IndoLEM, fold 01) | 77.75 | 77.51 | 77.55 |
| NERGRIT (IndoNLU) | 67.84 | 70.53 | 68.32 |
| Luthfi et al. (2014) Wikipedia gold | 77.16 | 77.56 | 76.13 |
| NERP (IndoNLU), truecased | 77.44 | 76.88 | 73.31 |

Single-run NER scores vary by about ±1–2 F; NERGRIT varies most (±2.4 over 3 seeds), and the released seed is the lowest of the three on it.

**All 18 labels: the NER-18 test set.** 931 sentences from the UD Indonesian-GSD and -CSUI test sets, 2,675 entities. **It was annotated by an LLM, not by humans**: independent first passes, a blind second pass on 200 sentences (exact-match agreement 0.963), and a review of every sentence against the guideline. No human has verified it yet, so read these as provisional.

| | F1 |
|---|---:|
| **All labels** | **81.23** (precision 83.30, recall 79.25; 3 seeds of this recipe: 81.09 ± 0.26; `id_core_web_md` 0.2.0: 79.37; `id_core_web_sm` 0.6.1: 76.67) |
| PERCENT, MONEY, ORDINAL, DATE, CARDINAL | 98.5, 93.9, 94.0, 86.0, 86.6 |
| GPE, PERSON, LANGUAGE, QUANTITY, ORG, TIME | 86.0, 85.4, 76.5, 85.4, 72.8, 66.7 |
| LOC, NORP, FAC | 64.5, 60.0, 62.3 |
| LAW, EVENT, WORK_OF_ART, PRODUCT | 37.0, 48.4, 44.9, 41.8: **unreliable** |

**Batch 3, translated text** (UD Indonesian-PUD test, 1,000 sentences, 1,976 entities, annotated the same way): **76.64** F (3 seeds of this recipe: 76.80; `id_core_web_md` 0.2.0: 75.96).

LANGUAGE, LAW and TIME have fewer than 20 mentions each.

**Silver dev set** (development only, listed separately in the evaluation results). It has gold person, organisation and place spans plus rule and LLM labels, made the same way as the training data. It overstates accuracy on some labels and understates it on others, so don't read its numbers as accuracy. For this model it gives 78.9, against 81.2 on the NER-18 test.

## Training data and licences

| Data | Used for | Licence |
|---|---|---|
| fastText Indonesian word vectors `cc.id.300` (Grave et al. 2018), 500,000 most frequent words, not pruned | Word vectors used by every component | CC BY-SA 3.0 |
| UD Indonesian-GSD and -CSUI r2.19 (train) | Tokenizer word list, tagging, lemmas, parsing | CC BY-SA 4.0 |
| IDN Tagged Corpus (Dinakaramani et al. 2014), mapped to UPOS | Extra POS data | **CC BY-NC-SA 4.0** |
| NERGRIT, NERP (IndoNLU); NER UI, NER UGM (IndoLEM) | NER (NERP truecased) | Not stated by the authors |
| Wikidata place names | Splitting PLACE into GPE / LOC / FAC in the training data | CC0 |
| spaCy lookup tables (`spacy-lookups-data`) | Tokenizer word list; lemma fallback (Indonesian lemma lookup table) | MIT |
| Indonesian Wikipedia, 2023-11-01 dump (105M words, filtered) | tok2vec pretraining (raw text, no labels) | CC BY-SA 3.0 / GFDL |
| Indo4B (IndoNLU): 99M words sampled from web, news and subtitle text, truecased | tok2vec pretraining (raw text, no labels) | Stated CC0 by SEACrowd; the texts themselves are third-party |
| 4,675 UD Indonesian-GSD and -CSUI train sentences, annotated with the 18 labels by an LLM, not human-verified | NER training (2,000 since 0.5.0, all since 0.6.0) | CC BY-SA 4.0 (the UD text's licence) |
| 2,000 Indonesian Wikipedia sentences picked for rare labels, annotated the same way | NER training (since 0.6.0) | CC BY-SA 3.0 / 4.0 |
| Qwen3 8B (local, via Ollama) | Classified ~3,000 span types already marked in NERP as ORG / PRODUCT / EVENT / WORK_OF_ART / DATE | Labels only; no model text is in the pipeline |

Test sentences from every frozen test set were removed from all training data, including the pretraining text.

## Limitations

- **Size.** A 324 MB wheel (605 MB installed), 9 times `id_core_web_md`'s, for +1.5 F on the human-annotated NER tests and +1.7 on the 18-label test (3-seed means). Parsing is no better. If NER matters less than size, use `id_core_web_md`.
- **PRODUCT, WORK_OF_ART, LAW and EVENT are unreliable** (37.0–48.4 F on the NER-18 test), and NORP, FAC and LOC are weak (60.0, 62.3, 64.5). ORG (72.8) is the weakest of the frequent labels.
- The NER-18 test and dev sets, and 6,675 training sentences, were annotated by an LLM, not by humans. The human-annotated 3-label test sets improved too, but the 18-label scores are provisional.
- Merging GPE, LOC and FAC back into one place label costs some place recall compared with a single PLACE label. 15–30% of training place mentions could not be typed, so they were left out of training.
- **Mostly formal written Indonesian** (news, Wikipedia). Expect lower accuracy on social media, informal or regional-language text.
- The two UD treebanks segment some words differently (e.g. hyphenated ranges, `Tbk.`); the tokenizer follows GSD.

## Changes in 0.1.1

- Several `id_core_web_*` packages can now be loaded in one Python process. Every package registers its custom components (`id_rule_ner`, `id_lemma_fallback`) under the same names, and importing a second package failed with spaCy error E004. Each component is now registered only once. To load several packages together, use the fixed versions of all of them: `id_core_web_sm` 0.6.2, `id_core_web_md` 0.2.1, `id_core_web_lg` 0.1.1 and `id_core_web_trf` 0.1.1.
- The models are those of 0.1.0, and the outputs are identical, so the results above still apply.

## Changes in 0.1.0

First release. It is `id_core_web_md` 0.2.0's recipe with the full vector table: the 500,000 most frequent fastText words each keep their own vector (`spacy init vectors --truncate 500000`, no `--prune`). The tok2vec was pretrained again with these vectors (same objective and text), then the UD and NER components trained from it on the same data. Chosen on the dev sets against 0.2.0's recipe and a 100,000-row table (3 seeds): LLM-annotated NER dev 75.02 → 77.22 (100k: 76.80), human NER dev splits 77.75 → 79.87 (100k: 79.16), GSD dev LAS 75.12 → 74.88 (100k: 75.28). Then scored once on the frozen tests (results above).

## Source

The full code, data pipeline and reports are in the project repository under `id-core-web-lg/` (this model), `id-core-web-md/` (`id_core_web_md`, whose configs this model shares) and `id-core-web-sm/` (shared code, data and reports): the data inventory, conventions, NER guideline, phase reports, the 3-seed noise study (docs/07), the pretraining report (docs/08) and the lemmatizer report (docs/09).

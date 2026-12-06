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
- name: id_core_web_md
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
      value: 0.9306
      name: UPOS accuracy
  - task:
      type: token-classification
      name: Morphological features
    dataset:
      type: universal_dependencies
      name: UD Indonesian-GSD r2.19 (test)
    metrics:
    - type: accuracy
      value: 0.9448
      name: Feats accuracy
  - task:
      type: token-classification
      name: Lemmatization
    dataset:
      type: universal_dependencies
      name: UD Indonesian-GSD r2.19 (test)
    metrics:
    - type: accuracy
      value: 0.8060
      name: Lemma accuracy
    - type: accuracy
      value: 0.9811
      name: Lemma accuracy (case-insensitive)
  - task:
      type: token-classification
      name: Dependency parsing
    dataset:
      type: universal_dependencies
      name: UD Indonesian-GSD r2.19 (test)
    metrics:
    - type: uas
      value: 0.8471
      name: UAS
    - type: las
      value: 0.7615
      name: LAS
  - task:
      type: token-classification
      name: Sentence segmentation
    dataset:
      type: universal_dependencies
      name: UD Indonesian-GSD r2.19 (test)
    metrics:
    - type: f1
      value: 0.8617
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
      value: 0.9440
      name: UPOS accuracy
  - task:
      type: token-classification
      name: Morphological features
    dataset:
      type: universal_dependencies
      name: UD Indonesian-CSUI r2.19 (test)
    metrics:
    - type: accuracy
      value: 0.9437
      name: Feats accuracy
  - task:
      type: token-classification
      name: Lemmatization
    dataset:
      type: universal_dependencies
      name: UD Indonesian-CSUI r2.19 (test)
    metrics:
    - type: accuracy
      value: 0.9281
      name: Lemma accuracy
    - type: accuracy
      value: 0.9712
      name: Lemma accuracy (case-insensitive)
  - task:
      type: token-classification
      name: Dependency parsing
    dataset:
      type: universal_dependencies
      name: UD Indonesian-CSUI r2.19 (test)
    metrics:
    - type: uas
      value: 0.8015
      name: UAS
    - type: las
      value: 0.6982
      name: LAS
  - task:
      type: token-classification
      name: Sentence segmentation
    dataset:
      type: universal_dependencies
      name: UD Indonesian-CSUI r2.19 (test)
    metrics:
    - type: f1
      value: 0.8415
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
      value: 0.9308
      name: UPOS accuracy
  - task:
      type: token-classification
      name: Morphological features
    dataset:
      type: universal_dependencies
      name: UD Indonesian-PUD r2.19 (test)
    metrics:
    - type: accuracy
      value: 0.9090
      name: Feats accuracy
  - task:
      type: token-classification
      name: Lemmatization
    dataset:
      type: universal_dependencies
      name: UD Indonesian-PUD r2.19 (test)
    metrics:
    - type: accuracy
      value: 0.9059
      name: Lemma accuracy
    - type: accuracy
      value: 0.9228
      name: Lemma accuracy (case-insensitive)
  - task:
      type: token-classification
      name: Dependency parsing
    dataset:
      type: universal_dependencies
      name: UD Indonesian-PUD r2.19 (test)
    metrics:
    - type: uas
      value: 0.8259
      name: UAS
    - type: las
      value: 0.6684
      name: LAS
  - task:
      type: token-classification
      name: Sentence segmentation
    dataset:
      type: universal_dependencies
      name: UD Indonesian-PUD r2.19 (test)
    metrics:
    - type: f1
      value: 0.9057
      name: Sentence F1
  - task:
      type: token-classification
      name: NER (PERSON/ORG/PLACE)
    dataset:
      type: indolem/nerui
      name: NER UI (IndoLEM, fold 01 test)
    metrics:
    - type: precision
      value: 0.8985
      name: NER precision
    - type: recall
      value: 0.8528
      name: NER recall
    - type: f1
      value: 0.8751
      name: NER F1
  - task:
      type: token-classification
      name: NER (PERSON/ORG/PLACE)
    dataset:
      type: indolem/nerugm
      name: NER UGM (IndoLEM, fold 01 test)
    metrics:
    - type: precision
      value: 0.7437
      name: NER precision
    - type: recall
      value: 0.8252
      name: NER recall
    - type: f1
      value: 0.7823
      name: NER F1
  - task:
      type: token-classification
      name: NER (PERSON/ORG/PLACE)
    dataset:
      type: indonlp/indonlu-nergrit
      name: NERGRIT (IndoNLU test)
    metrics:
    - type: precision
      value: 0.7006
      name: NER precision
    - type: recall
      value: 0.6599
      name: NER recall
    - type: f1
      value: 0.6796
      name: NER F1
  - task:
      type: token-classification
      name: NER (PERSON/ORG/PLACE)
    dataset:
      type: ialfina/ner-dataset-modified-dee
      name: Luthfi et al. (2014) Wikipedia gold standard
    metrics:
    - type: precision
      value: 0.8119
      name: NER precision
    - type: recall
      value: 0.7048
      name: NER recall
    - type: f1
      value: 0.7546
      name: NER F1
  - task:
      type: token-classification
      name: NER (PERSON/ORG/PLACE)
    dataset:
      type: indonlp/indonlu-nerp
      name: NERP (IndoNLU test, truecased)
    metrics:
    - type: precision
      value: 0.7086
      name: NER precision
    - type: recall
      value: 0.7742
      name: NER recall
    - type: f1
      value: 0.7400
      name: NER F1
  - task:
      type: token-classification
      name: NER, 18 OntoNotes labels (LLM-annotated test set, not human-verified)
    dataset:
      type: ner18-test
      name: 'NER-18 test: UD Indonesian-GSD and -CSUI r2.19 test sentences (931), annotated by an LLM, not human-verified'
    metrics:
    - type: precision
      value: 0.8078
      name: NER precision, all labels
    - type: recall
      value: 0.7761
      name: NER recall, all labels
    - type: f1
      value: 0.7916
      name: NER F1, all labels
    - type: f1
      value: 0.8250
      name: PERSON F1
    - type: f1
      value: 0.5664
      name: NORP F1
    - type: f1
      value: 0.5766
      name: FAC F1
    - type: f1
      value: 0.7029
      name: ORG F1
    - type: f1
      value: 0.8333
      name: GPE F1
    - type: f1
      value: 0.5833
      name: LOC F1
    - type: f1
      value: 0.3830
      name: PRODUCT F1
    - type: f1
      value: 0.4444
      name: EVENT F1
    - type: f1
      value: 0.4500
      name: WORK_OF_ART F1
    - type: f1
      value: 0.5185
      name: LAW F1
    - type: f1
      value: 0.7742
      name: LANGUAGE F1
    - type: f1
      value: 0.8664
      name: DATE F1
    - type: f1
      value: 0.5263
      name: TIME F1
    - type: f1
      value: 0.9815
      name: PERCENT F1
    - type: f1
      value: 0.9398
      name: MONEY F1
    - type: f1
      value: 0.8081
      name: QUANTITY F1
    - type: f1
      value: 0.9091
      name: ORDINAL F1
    - type: f1
      value: 0.8806
      name: CARDINAL F1
  - task:
      type: token-classification
      name: NER, 18 OntoNotes labels (LLM-annotated test set, not human-verified)
    dataset:
      type: ner18-test-pud
      name: 'NER-18 test, batch 3: UD Indonesian-PUD r2.19 test sentences (1,000, translated), annotated by an LLM, not human-verified'
    metrics:
    - type: precision
      value: 0.7688
      name: NER precision, all labels
    - type: recall
      value: 0.7389
      name: NER recall, all labels
    - type: f1
      value: 0.7535
      name: NER F1, all labels
    - type: f1
      value: 0.8178
      name: PERSON F1
    - type: f1
      value: 0.5778
      name: NORP F1
    - type: f1
      value: 0.2963
      name: FAC F1
    - type: f1
      value: 0.5831
      name: ORG F1
    - type: f1
      value: 0.7856
      name: GPE F1
    - type: f1
      value: 0.7045
      name: LOC F1
    - type: f1
      value: 0.3571
      name: PRODUCT F1
    - type: f1
      value: 0.7027
      name: EVENT F1
    - type: f1
      value: 0.4000
      name: WORK_OF_ART F1
    - type: f1
      value: 1.0000
      name: LAW F1
    - type: f1
      value: 0.3704
      name: LANGUAGE F1
    - type: f1
      value: 0.8447
      name: DATE F1
    - type: f1
      value: 0.8000
      name: TIME F1
    - type: f1
      value: 0.9767
      name: PERCENT F1
    - type: f1
      value: 0.8235
      name: MONEY F1
    - type: f1
      value: 0.7619
      name: QUANTITY F1
    - type: f1
      value: 0.8696
      name: ORDINAL F1
    - type: f1
      value: 0.8787
      name: CARDINAL F1
  - task:
      type: token-classification
      name: NER, 18 OntoNotes labels (silver dev, not a test set)
    dataset:
      type: silver-dev
      name: 'Silver dev set (1,362 sentences): gold PERSON/ORG/place spans plus rule and LLM labels, not human-annotated'
    metrics:
    - type: precision
      value: 0.7682
      name: NER precision, all labels (silver)
    - type: recall
      value: 0.7881
      name: NER recall, all labels (silver)
    - type: f1
      value: 0.7780
      name: NER F1, all labels (silver)
    - type: f1
      value: 0.8368
      name: PERSON F1 (silver)
    - type: f1
      value: 0.5714
      name: NORP F1 (silver)
    - type: f1
      value: 0.6771
      name: FAC F1 (silver)
    - type: f1
      value: 0.7049
      name: ORG F1 (silver)
    - type: f1
      value: 0.8537
      name: GPE F1 (silver)
    - type: f1
      value: 0.7174
      name: LOC F1 (silver)
    - type: f1
      value: 0.4382
      name: PRODUCT F1 (silver)
    - type: f1
      value: 0.4466
      name: EVENT F1 (silver)
    - type: f1
      value: 0.3913
      name: WORK_OF_ART F1 (silver)
    - type: f1
      value: 0.8421
      name: LAW F1 (silver)
    - type: f1
      value: 0.2222
      name: LANGUAGE F1 (silver)
    - type: f1
      value: 0.8335
      name: DATE F1 (silver)
    - type: f1
      value: 0.9250
      name: TIME F1 (silver)
    - type: f1
      value: 0.8571
      name: PERCENT F1 (silver)
    - type: f1
      value: 0.7945
      name: MONEY F1 (silver)
    - type: f1
      value: 0.8000
      name: QUANTITY F1 (silver)
    - type: f1
      value: 0.8791
      name: ORDINAL F1 (silver)
    - type: f1
      value: 0.8455
      name: CARDINAL F1 (silver)
---

# id_core_web_md

A medium-size Indonesian spaCy pipeline, built the way `en_core_web_md` relates to `en_core_web_sm`: the components of [`id_core_web_sm`](https://huggingface.co/firqaaa/id_core_web_sm) 0.6.1 plus **static word vectors**. These are 20,000 fastText vectors covering 500,000 words, used by every component. Over the small model, NER improves on both 18-label test sets and on all five human-annotated ones (3-seed means), and since 0.2.0 parsing improves too (LAS +0.5 to +0.7 over 3 seeds). CPU-only, about 16k words/s.

Components:
- a tokenizer that follows Universal Dependencies word segmentation;
- a morphologizer (UPOS + morphological features);
- a lemmatizer and a dependency parser;
- named entity recognition with the 18 OntoNotes labels;
- a sentence segmenter, included but disabled, as in English. The parser sets sentence boundaries.

> **Research use only.** Training data includes the IDN Tagged Corpus (CC BY-NC-SA 4.0). This model is licensed CC BY-NC-SA 4.0 and must not be used commercially. Several of the NER training sets have no stated licence ([details](#training-data-and-licences)).

| Feature | Description |
|---|---|
| **Name** | `id_core_web_md` |
| **Version** | `0.2.1` |
| **spaCy** | `>=3.8.18,<3.9.0` |
| **Default Pipeline** | `tok2vec`, `morphologizer`, `trainable_lemmatizer`, `id_lemma_fallback`, `parser`, `ner`, `id_rule_ner` |
| **Components** | `tok2vec`, `morphologizer`, `trainable_lemmatizer`, `id_lemma_fallback`, `parser`, `ner`, `id_rule_ner`, `senter` |
| **Vectors** | 500000 keys, 20000 unique vectors (300 dimensions) |
| **Sources** | [UD Indonesian-GSD r2.19](https://github.com/UniversalDependencies/UD_Indonesian-GSD): CC BY-SA 4.0<br>[UD Indonesian-CSUI r2.19](https://github.com/UniversalDependencies/UD_Indonesian-CSUI): CC BY-SA 4.0<br>[NERGRIT (IndoNLU)](https://github.com/IndoNLP/indonlu): not stated<br>[NERP (IndoNLU), truecased](https://github.com/IndoNLP/indonlu): not stated<br>[NER UI / NER UGM (IndoLEM)](https://github.com/indolem/indolem): not stated<br>[Wikidata place names](https://www.wikidata.org): CC0<br>[spacy-lookups-data id lemma table](https://github.com/explosion/spacy-lookups-data): MIT<br>[IDN Tagged Corpus (Dinakaramani et al. 2014), POS only](https://github.com/famrashel/idn-tagged-corpus): CC BY-NC-SA 4.0<br>UD Indonesian-GSD and -CSUI train sentences, 18-label NER annotated by an LLM, not human-verified (0.5.0: 2,000; 0.6.0: 4,675): CC BY-SA 4.0<br>Indonesian Wikipedia sentences (2,000) picked for rare labels, 18-label NER annotated by an LLM, not human-verified: CC BY-SA 3.0 / 4.0<br>[fastText Indonesian word vectors cc.id.300 (Grave et al. 2018; Common Crawl + Wikipedia), pruned to 20,000 rows / 500,000 words](https://fasttext.cc/docs/en/crawl-vectors.html): CC BY-SA 3.0<br>[Indonesian Wikipedia 2023-11-01 (tok2vec pretraining text)](https://dumps.wikimedia.org/idwiki/): CC BY-SA 3.0 / GFDL<br>[Indo4B sample, truecased (tok2vec pretraining text)](https://github.com/IndoNLP/indonlu): stated CC0 by SEACrowd; contents are third-party web, news and subtitle text |
| **License** | CC BY-NC-SA 4.0: research only (IDN Tagged Corpus is non-commercial); NER data licences unconfirmed |
| **Author** | [firqaaa](https://huggingface.co/firqaaa) |
| **Size** | 35.0 MB wheel (the small model: 14.0 MB) |
| **Speed** | ~16k words/s on an Apple M3 Pro CPU, about the same as the small model |

## Install and use

```bash
pip install https://huggingface.co/firqaaa/id_core_web_md/resolve/main/id_core_web_md-0.2.1-py3-none-any.whl
```

Earlier wheels are still in this repo: `id_core_web_md-0.2.0-py3-none-any.whl` and `id_core_web_md-0.1.0-py3-none-any.whl`.

**Renamed on 2026-12-04** from `id_core_news_md` to `id_core_web_md`, to match the `en_core_web_*` models it follows. The models are unchanged. The old wheels (`id_core_news_md-*-py3-none-any.whl`) are still in this repo, and the old repo address redirects here, so existing install links and `spacy.load("id_core_news_md")` keep working.

The small model without vectors is [`id_core_web_sm`](https://huggingface.co/firqaaa/id_core_web_sm). Its tokenizer, lemma fallback and rules are the same; this model's components are trained with the word vectors, from a tok2vec pretrained with them.

```python
import spacy

nlp = spacy.load("id_core_web_md")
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
| Word vectors | 20,000 × 300 fastText vectors (`cc.id.300`, trained on Common Crawl and Wikipedia) covering the 500,000 most frequent words. Pruned the way `en_core_web_md`'s are: rare words share the vector of their nearest frequent neighbour. Every component uses them; `token.vector` and `doc.similarity()` do too. |
| `ner` | All 18 OntoNotes labels: PERSON, NORP, FAC, ORG, GPE, LOC, PRODUCT, EVENT, WORK_OF_ART, LAW, LANGUAGE, DATE, TIME, PERCENT, MONEY, QUANTITY, ORDINAL, CARDINAL. |
| `id_rule_ner` | Rules for dates, times, money, percentages, quantities, ordinals, numbers, laws (`UU No. 11 Tahun 2008`), NORP, LANGUAGE, EVENT and WORK_OF_ART. It fills gaps left by `ner`, and fixes split date, number and law spans; it never overrides names. |

## Results

All scores are in % on frozen test sets that were never used for training or model selection (NER models are chosen on an LLM-annotated dev set and the human-annotated dev splits of the NER sets below). Evaluation is on raw text, so the pipeline's own tokenizer is included, which is how `en_core_web_sm` is reported.

**Tagging, lemmas and parsing** (UD r2.19 test sets):

| Test set | Token F | UPOS | Feats | Lemma | Lemma (case-insensitive) | UAS | LAS | Sentence F |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| GSD | 99.64 | 93.06 | 94.48 | 80.60 | 98.11 | 84.71 | 76.15 | 86.17 |
| CSUI | 98.99 | 94.40 | 94.37 | 92.81 | 97.12 | 80.15 | 69.82 | 84.15 |
| PUD | 99.43 | 93.08 | 90.90 | 90.59 | 92.28 | 82.59 | 66.84 | 90.57 |

These are the released pipeline's scores. **Lemma casing differs between treebanks.** GSD lowercases every lemma; CSUI and PUD keep the case of proper nouns, as this pipeline does. So GSD's case-sensitive lemma score is low for reasons of convention only. The case-insensitive column measures the lemmatization itself. Over 3 seeds, compared with 0.3.0's recipe, case-insensitive lemma accuracy is up +0.7 (GSD), +0.6 (CSUI) and +1.4 (PUD), and PUD's case-sensitive score rose from 80.0 to 90.1. 0.4.1's reduplication rule adds +0.3 (GSD), +0.1 (CSUI) and +0.3 (PUD) case-insensitive. Over 3 seeds against 0.1.0's recipe (the small model's UD components), LAS is +0.65 (GSD), +0.72 (CSUI) and +0.53 (PUD), and UAS +0.4 to +0.8. Sentence F is −1.0 on GSD but +1.2 (CSUI) and +1.4 (PUD). The released seed is below the mean on sentence F (GSD 86.2, CSUI 84.2).

For comparison, `en_core_web_sm` 3.8 reports LAS 89.9 on OntoNotes. It has about 13 times more training data than the ~116k words of UD Indonesian.

**NER on existing Indonesian test sets.** These annotate only persons, organisations and places, so GPE, LOC and FAC are scored together as PLACE, and other labels are ignored:

| Test set | F1 |
|---|---:|
| NER UI (IndoLEM, fold 01) | 87.51 |
| NER UGM (IndoLEM, fold 01) | 78.23 |
| NERGRIT (IndoNLU) | 67.96 |
| Luthfi et al. (2014) Wikipedia gold | 75.46 |
| NERP (IndoNLU), truecased | 74.00 |

Single-run NER scores vary by about ±1–2 F. Over 3 seeds the recipe averages NER UI 87.46, NER UGM 77.55, NERGRIT 68.32, Luthfi 76.13 and NERP 73.31 (0.1.0's recipe: 87.12, 75.98, 69.48, 74.43, 73.45; `id_core_web_sm` 0.6.1's: 84.64, 77.12, 67.43, 72.34, 73.00).

**All 18 labels: the NER-18 test set.** 931 sentences from the UD Indonesian-GSD and -CSUI test sets, 2,675 entities. **It was annotated by an LLM, not by humans**: independent first passes, a blind second pass on 200 sentences (exact-match agreement 0.963), and a review of every sentence against the guideline. No human has verified it yet, so read these as provisional.

| | F1 |
|---|---:|
| **All labels** | **79.16** (precision 80.78, recall 77.61; 3 seeds of this recipe: 79.37 ± 0.34; 0.1.0: 78.32; `id_core_web_sm` 0.6.1: 76.67) |
| PERCENT, MONEY, ORDINAL, DATE, CARDINAL | 98.2, 94.0, 90.9, 86.6, 88.1 |
| GPE, PERSON, LANGUAGE, QUANTITY, ORG, TIME | 83.3, 82.5, 77.4, 80.8, 70.3, 52.6 |
| LOC, NORP, FAC | 58.3, 56.6, 57.7 |
| LAW, EVENT, WORK_OF_ART, PRODUCT | 51.9, 44.4, 45.0, 38.3: **unreliable** |

**Batch 3, translated text** (UD Indonesian-PUD test, 1,000 sentences, 1,976 entities, annotated the same way): **75.35** F (3 seeds of this recipe: 75.96; 0.1.0: 73.84; `id_core_web_sm` 0.6.1: 70.56).

LANGUAGE, LAW and TIME have fewer than 20 mentions each.

**Silver dev set** (development only, listed separately in the evaluation results). It has gold person, organisation and place spans plus rule and LLM labels, made the same way as the training data. It scored 0.4.1 at 80.8 overall, 15 points above the NER-18 test, and overstated the rare labels most (LAW and LANGUAGE 100, NORP 88). For this model it gives 77.8, against 79.2 on the NER-18 test. Don't read its numbers as accuracy.

## Training data and licences

| Data | Used for | Licence |
|---|---|---|
| fastText Indonesian word vectors `cc.id.300` (Grave et al. 2018), pruned | Word vectors used by every component | CC BY-SA 3.0 |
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

- **PRODUCT, WORK_OF_ART, LAW and EVENT are unreliable** (38.3–51.9 F on the NER-18 test), and NORP, FAC and LOC are weak (56.6, 57.7, 58.3). ORG (70.3) is the weakest of the frequent labels.
- **NERGRIT is lower than in 0.1.0** (3-seed means 68.32 vs 69.48), though still above `id_core_web_sm` (67.43). The other four human-annotated test sets hold or improve.
- **Sentence segmentation on GSD-style text is weaker than in 0.1.0** (3-seed sentence F 87.0 vs 88.0); CSUI and PUD improve.
- The NER-18 test and dev sets, and 6,675 training sentences, were annotated by an LLM, not by humans. The human-annotated 3-label test sets improved too, but the 18-label scores are provisional.
- Merging GPE, LOC and FAC back into one place label costs some place recall compared with a single PLACE label. 15–30% of training place mentions could not be typed, so they were left out of training.
- **Mostly formal written Indonesian** (news, Wikipedia). Expect lower accuracy on social media, informal or regional-language text.
- The two UD treebanks segment some words differently (e.g. hyphenated ranges, `Tbk.`); the tokenizer follows GSD.

## Changes in 0.2.1

- Several `id_core_web_*` packages can now be loaded in one Python process. Every package registers its custom components (`id_rule_ner`, `id_lemma_fallback`) under the same names, and importing a second package failed with spaCy error E004. Each component is now registered only once. To load several packages together, use the fixed versions of all of them: `id_core_web_sm` 0.6.2, `id_core_web_md` 0.2.1, `id_core_web_lg` 0.1.1 and `id_core_web_trf` 0.1.1.
- The models are those of 0.2.0, and the outputs are identical, so the results above still apply.

## Changes in 0.2.0

The UD components (tagging, lemmas, parsing) and the NER component are now all trained with the word vectors, from a tok2vec pretrained with them (`spacy pretrain`, character objective, one pass over the same Wikipedia + Indo4B text). 0.1.0 had kept the small model's UD components, because training them with the vectors but without pretraining cost 0.6 LAS. Chosen on the dev sets (GSD dev LAS 74.59 → 75.12, LLM-annotated NER dev 74.10 → 75.02, human NER dev splits 77.63 → 77.75, over 3 seeds), then scored once on the frozen tests: LAS +0.5 to +0.7 on all three UD test sets, both 18-label NER tests +1.3 and +2.6, the human-annotated NER tests +0.5 on average (NERGRIT −1.2). Same data, size and speed as 0.1.0.

## Changes in 0.1.0

First release. It is `id_core_web_sm` 0.6.1 with a NER component retrained with the word vectors, on the same data. The NER data is the older NER datasets plus 6,675 LLM-annotated sentences. The model was chosen on the LLM-annotated dev set (73.74 → 74.10 over 3 seeds) and on the human-annotated NER dev splits (76.43 → 77.63). Training the UD components with the vectors instead of the pretrained tok2vec cost 0.6 LAS, so they are kept from `id_core_web_sm` 0.6.1. For the small model's version history, see its model card.

## Source

The full code, data pipeline and reports are in the project repository under `id-core-web-md/` (this model) and `id-core-web-sm/` (shared code, data and reports): the data inventory, conventions, NER guideline, phase reports, the 3-seed noise study (docs/07), the pretraining report (docs/08) and the lemmatizer report (docs/09).

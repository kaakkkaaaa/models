# 09 · Lemmatizer: one casing convention and a fallback for unseen words

Lemmas were the weakest part of the pipeline: in 0.3.0, PUD scored 80.0 against 95.5 on GSD (3-seed means). Two causes turned up:
- the training treebanks disagree on how to write lemma casing;
- the trained lemmatizer is much worse on words it never saw.

0.4.0 fixes both.

All development used **GSD dev** only. The frozen test sets were scored once, at the end, as mean ± standard deviation over 3 seeds ([`metrics/seeds/summary-lemma.md`](../metrics/seeds/summary-lemma.md)).

## 1. Diagnosis (GSD dev, 0.3.0 pipeline)

| | Tokens | Lemma accuracy |
|---|---:|---:|
| Words seen in UD training | 11,390 | 97.2% |
| **Unseen words** | 1,231 (10%) | **82.5%** |

The 536 errors fell into three groups:
- **Case only:** 204 (38%). For example, `APRI` vs gold `apri`, and `Mariko` vs `mariko`.
- **Reduplication:** 50. The model leaves `anjing-anjing` whole; the gold lemma is `anjing`.
- **Other:** 282. Mostly affixes on unseen words: `menugaskan` → model `nugas`, gold `tugas`; and `penjatahan` → `jatah`.

### The casing clash

| Treebank | Proper-noun lemmas | Other lemmas | Source of the lemmas |
|---|---|---|---|
| GSD | lowercase (17,911 of 17,913) | lowercase | MorphInd (automatic), corrected 2021 |
| CSUI | **as written** (2,293 of 2,422) | 4.6% capitalised, e.g. sentence-initial `Penerimaan` | Aksara (automatic), manually corrected |
| PUD | not documented | | manual revision by Alfina et al. (2019–2020), the team behind CSUI |

UD's general guidelines give proper nouns a capitalised lemma, as do spaCy's English models. The model had been trained on both conventions and followed neither consistently.

**Decision (by the user): UD/spaCy style.** Proper-noun lemmas keep the word's case; SYM and X are left as they are; everything else is lowercase. This lowers GSD's case-sensitive lemma score, because GSD's gold is all lowercase. So every lemma score is now reported two ways: case-sensitive, against each treebank's own convention, and **case-insensitive**, which measures the lemmatization itself.

## 2. Changes

1. **Training data in one convention.** [`scripts/normalize_lemmas.py`](../scripts/normalize_lemmas.py) rewrites the casing of the UD train and dev lemmas: 16,627 proper-noun lemmas and 660 others in train. Tags, features and trees are unchanged (checked). The frozen test sets are never rewritten. The UD model is retrained from the 0.3.0 pretrained tok2vec.
2. **`id_lemma_fallback`**, a component after the trained lemmatizer ([`scripts/id_lemma.py`](../scripts/id_lemma.py), with data from [`scripts/build_lemma_data.py`](../scripts/build_lemma_data.py)). It changes only words whose form never occurs in UD training:

   | Step | Rule | GSD dev, unseen words it decides: model right → rule right |
   |---|---|---|
   | 1 | PROPN: lemma = the word as written | 824 → 824 (same, case-insensitive) |
   | 2 | spaCy's Indonesian lemma lookup table (`spacy-lookups-data`, MIT; 36,872 forms) | **34 → 102** of 119 |
   | 3 | Full reduplication `X-X` → lemma of `X` (lexicalised `masing-masing` kept) | **0 → 21** of 22 |
   | 4 | VERB only: affix stripping (meN-/peN- with nasal restoration, ber-, ter-, di-, ke-, se-, per-; -kan, -an, -i; particles), accepted only if the root is a known root (UD training lemmas plus the table's lemmas: 11,922) | **37 → 41** of 51 |

   The stripper was first tried on all parts of speech and lost on nouns and adjectives (17 → 6), where UD often keeps derived forms (`keterampilan`, `pejalan`). That's why it is restricted to verbs, matching UD's rule that active and passive verbs share a lemma.
3. The component also applies the casing convention to every token.

On GSD dev, case-insensitive lemma accuracy went from 97.37 to 98.11, and on unseen words to 95.8.

## 3. Results (frozen tests, 3 seeds)

| Lemma accuracy | 0.3.0 recipe | 0.4.0 recipe | Change |
|---|---:|---:|---:|
| GSD, case-insensitive | 97.15 ± 0.04 | 97.81 ± 0.16 | **+0.66** |
| CSUI, case-insensitive | 96.22 ± 0.21 | 96.80 ± 0.17 | **+0.58** |
| PUD, case-insensitive | 90.39 ± 0.15 | 91.76 ± 0.09 | **+1.37** |
| GSD, case-sensitive (gold all lowercase) | 95.48 ± 0.11 | 80.29 ± 0.15 | −15.2 (convention) |
| CSUI, case-sensitive | 89.19 ± 0.75 | 92.57 ± 0.17 | **+3.4** |
| PUD, case-sensitive | 79.99 ± 0.24 | 90.06 ± 0.07 | **+10.1** |

- **Better lemmatization on all three test sets:** the case-insensitive gains are well beyond the run-to-run spread.
- **PUD follows CSUI's convention.** Its case-sensitive score rises by 10 points, which confirms the inference made before testing from who revised it. The 0.3.0 numbers alone already showed that over half of PUD's lemma gap was casing: 80.0 case-sensitive vs 90.4 case-insensitive.
- **GSD's case-sensitive drop is the accepted cost of the convention.** Its lemmas did not get worse.
- **Other scores are unchanged within noise.** LAS moved +0.1 / +0.8 / +0.7 (GSD / CSUI / PUD) and UPOS ±0.1. The NER models are the same as 0.3.0's.

## 4. Release

**0.4.0** is the seed-0 UD model trained on the case-normalised lemmas, plus the 0.3.0 NER model and `id_lemma_fallback` (`weasel run assemble-0.4.0`, `package`, `push-hf`). Its scores match the seed-0 run of `pipe-lem` exactly ([`metrics/v0.4.0/`](../metrics/v0.4.0/)). The lookup table's licence (MIT) is listed in the pipeline's metadata.

Case-sensitive lemma scores in this report come from `spacy evaluate`. Case-insensitive ones come from [`scripts/evaluate_lemma.py`](../scripts/evaluate_lemma.py), which skips tokens without a gold lemma, so its case-sensitive figure differs from spaCy's by up to 0.7.

## Next

- **Seen words are left to the trained model, including its mistakes.** For example, `anak-anak` occurs in training, so the reduplication rule doesn't apply, and 0.4.0 lemmatizes it as `anak-anak` instead of `anak`. Applying the reduplication rule to seen words too should be tested on GSD dev.
- The trained lemmatizer still makes 321 errors on seen words in GSD dev (97.2% accuracy). Most are derived nouns and proper nouns where the gold is inconsistent (`kebangkitan` → `bangkit` as NOUN, kept whole as PROPN).
- A larger root list would let the stripper decide more verbs. KBBI-derived lists such as Kateglo are non-commercial, which is fine for this research-only model, but the licence must be checked first.

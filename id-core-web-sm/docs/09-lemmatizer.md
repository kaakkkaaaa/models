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

## 5. Follow-up: reduplication of seen words

0.4.0 left words seen in UD training to the trained model, and it kept many full reduplications whole: `toko-toko`, `hak-hak`, even `benarbenar`. On GSD dev it got only 29 of the 60 seen `X-X` tokens right, although UD training gives the half (`toko`) in most cases.

**Change** ([`scripts/id_lemma.py`](../scripts/id_lemma.py), data from [`scripts/build_lemma_data.py`](../scripts/build_lemma_data.py)):
- Seen full reduplications also get the lemma of `X`, except PROPN tokens and lexicalised forms.
- **The lemma of `X`:** its most frequent UD training lemma, else the lookup table's, else `X` itself. This now also applies to unseen reduplications. Affix stripping is no longer used here: it turned `laki-laki` into `lak`.
- **Lexicalised now means the training data lemmatizes the form whole more often than as the half.** Before, a single whole-form annotation was enough, which exempted `benar-benar` (1 whole of 8) and `proyek-proyek`. Only `debitur-debitur` and `direktur-direktur` remain, with one annotation each. In training, even `masing-masing` is lemmatized `masing` 25 times out of 31.
- The rule applies only when the data has the new `train_lemma` table, so pipelines built with 0.4.0's data behave exactly as before (checked: GSD dev unchanged). `weasel run build-lemma-data` now writes the new data, so rebuilding 0.4.0 with `assemble-0.4.0` would include the rule. The published 0.4.0 wheel was built with the earlier data.

**GSD dev:** full reduplications right went from 51 to 82 of 84. Case-insensitive lemma accuracy went from 97.98 to 98.23. Keeping affix stripping for the half scored 98.21.

**Frozen tests, 3 seeds** (the 0.4.0 models with the new lemma data; [`metrics/seeds/summary-redup.md`](../metrics/seeds/summary-redup.md), `weasel run seeds-redup`):

| Lemma accuracy | 0.4.0 recipe | With seen reduplication | Change |
|---|---:|---:|---:|
| GSD, case-insensitive | 97.81 ± 0.16 | 98.09 ± 0.16 | **+0.28** |
| CSUI, case-insensitive | 96.80 ± 0.17 | 96.89 ± 0.17 | +0.09 |
| PUD, case-insensitive | 91.76 ± 0.09 | 92.10 ± 0.09 | **+0.34** |
| GSD, case-sensitive | 80.29 ± 0.15 | 80.58 ± 0.16 | +0.29 |
| CSUI, case-sensitive | 92.57 ± 0.17 | 92.67 ± 0.17 | +0.10 |
| PUD, case-sensitive | 90.06 ± 0.07 | 90.40 ± 0.06 | +0.34 |

The rule is deterministic, so each seed shows the same gain (GSD +0.27 to +0.30, CSUI +0.09 to +0.10, PUD +0.33 to +0.35). Every other score, including NER and the silver dev, is identical.

**Released as 0.4.1** (`weasel run assemble-0.4.1`, `package`, `push-hf`): the 0.4.0 models with the new lemma data. Its scores match the seed-0 run of `pipe-redup` exactly ([`metrics/v0.4.1/`](../metrics/v0.4.1/)).

## Next

- The trained lemmatizer still makes about 300 errors on seen words in GSD dev. Most are derived nouns and proper nouns where the gold is inconsistent (`kebangkitan` → `bangkit` as NOUN, kept whole as PROPN).
- Remaining reduplication errors on GSD dev: `Raja-Raja` tagged PROPN (left alone by the rule) and `2-2` (NUM). Partial reduplications with affixes (`diiris-iris` → `iris`) are not handled.
- A larger root list would let the stripper decide more verbs. KBBI-derived lists such as Kateglo are non-commercial, which is fine for this research-only model, but the licence must be checked first.

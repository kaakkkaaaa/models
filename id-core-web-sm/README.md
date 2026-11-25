# id-core-web-sm

An Indonesian pipeline built the way spaCy's `en_core_web_sm` is: a CPU model with no static vectors and the components tok2vec, morphologizer, trainable lemmatizer, parser, senter and ner.

| Field | What it records |
| --- | --- |
| **Language and data** | Indonesian (`ind` / spaCy `id`). Parser and tagger: UD GSD + CSUI, 5,131 sentences (~116k words). NER: NERGRIT + NER UI + NER UGM, 4,774 sentences, 3 labels. See [docs/01-data-inventory.md](docs/01-data-inventory.md). |
| **Source** | `en_core_web_sm` 3.8.0 (Explosion), trained with spaCy 3.8 on OntoNotes 5 + ClearNLP dependency conversion + WordNet 3.0. Reference code: spaCy 3.8.18 (pinned in `uv.lock`). |
| **Result** | Phase 0 baseline below. The English model reports LAS 89.9, UAS 91.8, sentence F 90.7, NER F 84.3 (18 labels). |

## Status: Phase 0 done

| Step | Output |
|---|---|
| 1. Sources pinned and licences checked | [`project.yml`](project.yml) assets, [docs/01-data-inventory.md](docs/01-data-inventory.md), [generated inventory](docs/generated/inventory.md) |
| 2. Conventions fixed | [docs/02-conventions.md](docs/02-conventions.md), [docs/03-ner-guideline.md](docs/03-ner-guideline.md), [`mappings/`](mappings/) |
| 3. Test sets frozen | [docs/04-test-sets.md](docs/04-test-sets.md), [`manifests/frozen-test-sets.sha256`](manifests/frozen-test-sets.sha256), NER-18 annotation batches in [`annotation/ner-test/`](annotation/ner-test/) |
| 4. Baselines trained | [docs/generated/baseline-metrics.md](docs/generated/baseline-metrics.md) |

## Phase 0 baseline

Raw-text evaluation: the pipeline tokenizes the sentence text itself, which is how `en_core_web_sm` is reported. All scores in %.

| Test set | UPOS | Feats | Lemma | UAS | LAS | Sent F |
|---|---:|---:|---:|---:|---:|---:|
| UD GSD test | 91.53 | 92.78 | 93.95 | 78.51 | 70.75 | 86.91 |
| UD CSUI test | 91.43 | 91.74 | 86.51 | 73.90 | 61.11 | 89.66 |
| UD PUD test | 89.96 | 88.08 | 79.06 | 75.99 | 61.06 | 92.31 |

| NER test set (PERSON / ORG / PLACE) | P | R | F |
|---|---:|---:|---:|
| NER UI | 88.54 | 80.83 | 84.51 |
| NER UGM | 75.14 | 77.04 | 76.08 |
| NERGRIT | 71.00 | 62.65 | 66.56 |
| Luthfi et al. (2014) Wikipedia gold | 73.71 | 60.64 | 66.54 |
| NERP (lowercase; not in training) | 67.59 | 6.20 | 11.35 |

The gold-token scores, which remove tokenizer errors, are in [baseline-metrics.md](docs/generated/baseline-metrics.md). The tokenizer accounts for about 2–4 LAS points.

## What the baseline shows

- **The tokenizer is the first fix.** spaCy's default `id` tokenizer reaches token F 95.7–96.6 against UD words. Its main errors are clitics left attached (`dirinya`, `Apakah`) and reduplications split at the hyphen (`konsep-konsep`). Giving the model gold tokens raises LAS by 2.0 (GSD), 2.4 (CSUI) and 2.9 (PUD).
- **The parser is limited by data.** LAS 61–71 against English's 89.9 matches the gap in training size: about 116k words here against OntoNotes' roughly 1.5M.
- **Lemmas don't transfer across treebanks.** Lemma accuracy is 94.0 on GSD but 86.5 on CSUI and 79.1 on PUD. GSD's lemmas came from MorphInd and CSUI's from Aksara. One likely cause is different conventions between the treebanks, which should be checked before adding silver lemmas.
- **Casing matters for NER.** On lowercased NERP the cased model recovers only 6% of entities. NERP needs truecasing before it can be used.
- **ORG is the weakest NER label** (F 47–82). Organisation names overlap with places and persons and vary the most.

## Run it

```bash
uv sync
uv run weasel assets           # download pinned sources (~40 MB)
uv run weasel run phase0       # inventory, mappings, conversion, frozen check, tokenizer check, training, evaluation
```

On an 11-core laptop CPU, NER trained in about 4 minutes and UD in about 11 (early stopping). `freeze` is a one-time command and isn't part of the workflow ([why](docs/04-test-sets.md)).

## Next (Phase 1)

1. Annotate the NER-18 test set (batches 1–2, 931 sentences) by following [docs/04-test-sets.md](docs/04-test-sets.md).
2. Build a clitic-aware tokenizer: the target is token F ≥ 99 on UD.
3. Add NER rules for DATE, TIME, MONEY, PERCENT, CARDINAL, ORDINAL, QUANTITY and LAW. Then split PLACE into GPE/LOC/FAC on the existing NER data with an LLM, measured against the NER-18 test set.
4. Silver trees from several parsers that agree with each other. POS from IDN (only if the model will be non-commercial) and POSP through the mapping tables.

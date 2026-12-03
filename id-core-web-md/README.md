# id-core-web-md

A medium-size Indonesian spaCy pipeline, built the way `en_core_web_md` relates to `en_core_web_sm`: the same components as [`id-core-web-sm`](../id-core-web-sm/), plus **static word vectors**. It sits next to the small model and doesn't replace it.

**Version 0.2.0 is published on Hugging Face: [this link](https://huggingface.co/firqaaa/id_core_news_md)** (35.0 MB wheel, about the same speed as the small model). Install:

```bash
pip install https://huggingface.co/firqaaa/id_core_news_md/resolve/main/id_core_news_md-0.2.0-py3-none-any.whl
```

This folder also builds **`id_core_news_lg`**, the same recipe with a vector for each of the 500,000 most frequent words instead of 20,000 shared ones, like `en_core_web_lg` ([below](#id_core_news_lg-010-the-full-vector-table)). **Version 0.1.0 is published on Hugging Face: [this link](https://huggingface.co/firqaaa/id_core_news_lg)** (324 MB wheel, same speed). Install:

```bash
pip install https://huggingface.co/firqaaa/id_core_news_lg/resolve/main/id_core_news_lg-0.1.0-py3-none-any.whl
```

## How it is built

- **Word vectors:** Indonesian fastText vectors (`cc.id.300`, trained on Common Crawl and Wikipedia by Facebook AI; CC BY-SA 3.0), pruned like `en_core_web_md`. The 500,000 most frequent words map onto 20,000 vector rows (`spacy init vectors --truncate 500000 --prune 20000`; 39 MB).
- **Pretrained tok2vec with the vectors (since 0.2.0):** `spacy pretrain` with the small model's objective and text (one pass over Wikipedia + truecased Indo4B), but with the vectors as an extra input (`configs/pretrain-md.cfg`). Run on a Colab T4, about 2.5 h and 2.2 compute units.
- **NER:** trained with the vectors (`configs/ner-udtok-md.cfg`, `include_static_vectors = true`) from that tok2vec, on the data of `id_core_news_sm` 0.6.1: the older NER sets plus 6,675 Claude-annotated sentences.
- **Tagging, lemmas, parsing:** trained the same way (`configs/ud-udtok-md.cfg`) on the UD data of `id_core_news_sm` 0.6.1. In 0.1.0 these were the small model's UD model: with the vectors but without pretraining, parsing was worse (below).
- **The rest is shared with the small model:** tokenizer, lemma fallback and rules (v0.2 conventions).

`scripts/` and `corpus/` are symlinks into `../id-core-web-sm`. The code, the training data and the frozen test sets are shared, while this folder keeps its own `training/`, `metrics/` and `assets/`. Run the scripts from this folder with the small model's environment: `uv run --project ../id-core-web-sm python ...`.

## Results so far (dev sets only, 3 seeds)

| | `sm` 0.6.1 | `md`, vectors everywhere, no pretraining | **`md` hybrid: 0.6.1 UD + vectors NER** |
|---|---:|---:|---:|
| NER, Claude dev set | 73.74 | 74.09 | **74.10** |
| NER, human dev splits (average) | 76.43 | 77.62 | **77.63** |
| GSD dev UPOS / LAS | 92.91 / 74.59 | 92.89 / 73.97 | 92.91 / 74.59 |

- **NER improves on both dev sets.** Every human split goes up: NERGRIT 70.9 → 72.6, NER UI 86.1 → 87.6, NER UGM 74.7 → 75.4, NERP 74.1 → 75.0. This is the first change to do that. Data-mix changes ([../id-core-web-sm/docs/14](../id-core-web-sm/docs/14-nergrit-check.md)) only traded one dev set against the other.
- **For parsing, the vectors don't replace the pretrained tok2vec** (−0.6 LAS). That's why the hybrid keeps the small model's UD model.
- **Released as 0.1.0:** the hybrid, seed 0 (`weasel run assemble-0.1.0`, `package`, `push-hf`). Its scores match the seed-0 run exactly, and its UD scores equal `id_core_news_sm` 0.6.1's ([`metrics/v0.1.0/`](metrics/v0.1.0/)). Release against release: NER-18 test 78.32 (sm 0.6.1: 76.67), PUD 73.84 (70.56), NERGRIT / NER UI / NER UGM / Luthfi / NERP 69.34 / 88.10 / 76.98 / 74.49 / 73.35 (68.00 / 84.24 / 76.34 / 72.57 / 73.97).
- **Next:** done in 0.2.0; see below.

## Frozen test sets (3 seeds, scored once after the dev-set choice)

| Test set | `sm` 0.6.1 recipe | **`md` hybrid** | Change |
|---|---:|---:|---:|
| NER-18 batches 1–2, 18 labels (Claude-annotated) | 76.81 ± 0.12 | **78.06 ± 0.48** | +1.3 |
| NER-18 PUD, translated (Claude-annotated) | 71.31 ± 0.67 | **73.40 ± 0.58** | +2.1 |
| NERGRIT (human, PERSON/ORG/PLACE) | 67.43 ± 0.65 | **69.48 ± 1.01** | +2.1 |
| NER UI (human) | 84.64 ± 1.15 | **87.12 ± 1.65** | +2.5 |
| NER UGM (human) | 77.12 ± 0.96 | 75.98 ± 0.89 | −1.1 |
| Luthfi Wikipedia gold (human) | 72.34 ± 0.20 | **74.43 ± 0.50** | +2.1 |
| NERP, truecased (human) | 73.00 ± 1.54 | 73.45 ± 1.63 | +0.5 |
| UD GSD / CSUI / PUD (UPOS, LAS) | | identical | same UD model |

NER-18 by label, `sm` → `md`:
- largest gains: PRODUCT 32.5 → 40.1, EVENT 36.4 → 43.1, LAW 31.8 → 37.2, WORK_OF_ART 38.2 → 41.0, ORG 66.4 → 69.3;
- frequent labels: PERSON 78.8 → 80.5, GPE 80.7 → 82.4;
- slightly down: LOC 59.0 → 57.6.

**The dev-set gain carries over to the tests**, unlike the data-mix experiments of the small model. Every test set improves except NER UGM: −1.1 on its test split, although its dev split improved (74.7 → 75.4). The cost is size: about 54 MB unpacked, against about 14 MB for the small model's wheel. Metrics are in `metrics/seeds/` and `metrics/test-pud/`.

## 0.2.0: pretraining with the vectors

The 0.1.0 hybrid kept the small model's UD model, because the vectors alone (without pretraining) parsed 0.6 LAS worse. 0.2.0 pretrains the tok2vec with the vectors as input, then trains UD and NER from it (`seeds-md-pretrain`). Dev sets, 3 seeds:

| | 0.1.0 hybrid | **pretrained with vectors** |
|---|---:|---:|
| GSD dev UPOS / LAS | 92.91 / 74.59 | 93.03 / **75.12** |
| GSD dev sentence F | 88.94 | 87.43 |
| NER, Claude dev set | 74.10 | **75.02** |
| NER, human dev splits (average) | 77.63 | 77.75 |

It won on LAS and the Claude dev set and tied on the human dev splits, but lost on GSD dev sentence F. Two candidates were then scored once on the frozen tests (`test-md-pretrain`, [`metrics/seeds/summary-pretrain-md.md`](metrics/seeds/summary-pretrain-md.md)): everything from the new tok2vec (`pipe-mdp`), and the 0.1.0 hybrid with only the new NER (`pipe-hybp`). 3 seeds:

| Test set | 0.1.0 hybrid | **`pipe-mdp`** | Change |
|---|---:|---:|---:|
| GSD LAS / sentence F | 75.56 / 88.00 | 76.21 / 87.03 | +0.65 / −1.0 |
| CSUI LAS / sentence F | 69.72 / 84.89 | 70.44 / 86.07 | +0.72 / +1.2 |
| PUD LAS / sentence F | 67.06 / 90.23 | 67.59 / 91.63 | +0.53 / +1.4 |
| NER-18, batches 1–2 / PUD (Claude-annotated) | 78.06 / 73.40 | 79.37 / 75.96 | +1.3 / +2.6 |
| NERGRIT | 69.48 | 68.32 | −1.2 |
| NER UI / NER UGM | 87.12 / 75.98 | 87.46 / 77.55 | +0.3 / +1.6 |
| Luthfi / NERP | 74.43 / 73.45 | 76.13 / 73.31 | +1.7 / −0.1 |

- **Parsing improves on all three treebanks**, the first UD gain for the md model. Sentence F drops only on GSD.
- **NER mostly improves**, and here the human-annotated tests move with the Claude-annotated ones (average of the five human sets +0.5). NERGRIT is the exception (−1.2).
- **Why NERGRIT drops: more entities found, ORG in particular.** On NERGRIT test (688 entities, 3 seeds), both recipes get the same number right (460 vs 458); 0.2.0 makes about 11 more spurious predictions. ORG recall rises 52.4 → 60.2 and precision falls 48.5 → 43.8. The NERGRIT dev split shows the same shift (+12 spurious) but also 11 more correct entities, so its F rises (+0.6). Most new false positives are capitalised common words and titles tagged as names: animals (`Gajah`), genres (`Mandopop`), an era (`Orde Baru`), films and series as ORG (`Prison Break`, `Road House`). Some are real organisations that NERGRIT leaves unmarked (`Naif`, `DEC`, `Twitter`), so the true loss is smaller. Not tuned on the test split; the lasting fix is more training examples of titles of works (WORK_OF_ART is 45 F on the NER-18 test).
- `pipe-hybp` has the same NER scores and the old UD scores, so it loses to `pipe-mdp`.
- **Released as 0.2.0:** `pipe-mdp`, seed 0 (`weasel run assemble-0.2.0`, `package`, `push-hf`). Its scores match the seed-0 run exactly ([`metrics/v0.2.0/`](metrics/v0.2.0/)); same speed as 0.1.0. Release against release: GSD / CSUI / PUD LAS 76.15 / 69.82 / 66.84 (0.1.0: 75.40 / 68.89 / 66.82), sentence F 86.17 / 84.15 / 90.57 (88.42 / 85.44 / 90.79), NER-18 test 79.16 (78.32), PUD 75.35 (73.84), NERGRIT / NER UI / NER UGM / Luthfi / NERP 67.96 / 87.51 / 78.23 / 75.46 / 74.00 (69.34 / 88.10 / 76.98 / 74.49 / 73.35). The released seed is below the 3-seed mean on GSD and CSUI sentence F.

## id_core_news_lg 0.1.0: the full vector table

0.2.0's vectors are pruned: the 500,000 most frequent words share 20,000 rows. Two larger tables were tried with the same recipe (`vectors-lg`), each with its own pretrained tok2vec (one pass, on a Colab T4 and on the Mac): 100,000 rows (pruned the same way) and 500,000 rows (one vector per word, like `en_core_web_lg`). Dev sets, 3 seeds (`seeds-lg-p100k`, `seeds-lg-t500k`):

| | 0.2.0 (20k rows) | 100k rows | **500k rows** |
|---|---:|---:|---:|
| Pipeline size on disk | 54 MB | 146 MB | 605 MB |
| GSD dev UPOS / LAS | 93.03 / 75.12 | 93.13 / 75.28 | 93.10 / 74.88 |
| GSD dev sentence F | 87.43 | 87.31 | **89.48** |
| NER, Claude dev set | 75.02 | 76.80 | **77.22** |
| NER, human dev splits (average) | 77.75 | 79.16 | **79.87** |

Both were then scored once on the frozen tests (`test-lg`, [`metrics/seeds/summary-lg.md`](metrics/seeds/summary-lg.md)), 3 seeds:

| Test set | 0.2.0 | 100k rows | **500k rows** |
|---|---:|---:|---:|
| GSD LAS / sentence F | 76.21 / 87.03 | 76.01 / 86.73 | 75.86 / 88.16 |
| CSUI LAS / sentence F | 70.44 / 86.07 | 70.64 / 87.40 | 71.54 / 85.59 |
| PUD LAS / sentence F | 67.59 / 91.63 | 67.37 / 91.73 | 66.99 / 90.00 |
| NER-18, batches 1–2 / PUD (Claude-annotated) | 79.37 / 75.96 | 80.35 / 76.66 | **81.09 / 76.80** |
| NERGRIT / NER UI / NER UGM | 68.32 / 87.46 / 77.55 | 70.00 / 87.24 / 76.78 | 70.53 / 87.90 / 77.51 |
| Luthfi / NERP | 76.13 / 73.31 | 76.97 / 75.62 | 77.56 / 76.88 |
| Average of the five human NER sets | 76.55 | 77.32 | **78.08** |

- **NER improves with the number of vector rows**, on the dev sets and on the tests. The test gains are about two-thirds of the dev gains. With 500k rows every human-annotated test set holds or improves, and NERGRIT recovers what 0.2.0 lost.
- **Tagging and parsing don't change**: UPOS +0.1 to +0.3, LAS and sentence F move both ways within the seed spread.
- **Decision:** 100k rows gives about half the NER gain for a pipeline 3 times larger, so `id_core_news_md` stays at 0.2.0. 500k rows is released as a separate package, **`id_core_news_lg` 0.1.0**: seed 0 (`weasel run assemble-lg-0.1.0`, `package-lg`, `push-hf-lg`; model card in `model-card-lg/README.md`). Its scores match the seed-0 run exactly ([`metrics/lg-v0.1.0/`](metrics/lg-v0.1.0/)); same speed as md. Release against md 0.2.0: GSD / CSUI / PUD LAS 76.11 / 71.21 / 66.68 (76.15 / 69.82 / 66.84), NER-18 test 81.23 (79.16), PUD 76.64 (75.35), NERGRIT / NER UI / NER UGM / Luthfi / NERP 67.84 / 87.76 / 77.75 / 77.16 / 77.44 (67.96 / 87.51 / 78.23 / 75.46 / 74.00). The released seed is the lowest of the three on NERGRIT (3-seed mean 70.53).

## Commands

See `project.yml`:
- `vectors`: prune the downloaded vectors;
- `seeds-md`: train the NER and UD models with vectors, 3 seeds;
- `hybrid-md`: assemble the hybrid with the small model's UD models and score the dev sets;
- `seeds-md-pretrain`: UD and NER from the tok2vec pretrained with the vectors, 3 seeds, scored on the dev sets;
- `test-md-pretrain`: frozen tests for that recipe and for the hybrid with its NER only;
- `vectors-lg`: the 100,000- and 500,000-row vector tables;
- `seeds-lg-p100k`, `seeds-lg-t500k`: the 0.2.0 recipe with each table and its own pretrained tok2vec, 3 seeds, scored on the dev sets;
- `test-lg`: frozen tests for both, against 0.2.0;
- `assemble-0.1.0`, `assemble-0.2.0`, `package`, `push-hf`: build and publish a release (`package` and `push-hf` build `vars.version`). The model card is in `model-card/README.md`.
- `assemble-lg-0.1.0`, `package-lg`, `push-hf-lg`: the same for `id_core_news_lg` (`vars.lg_version`; model card in `model-card-lg/README.md`).

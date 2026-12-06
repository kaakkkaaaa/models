# id-core-web-lg

A large Indonesian spaCy pipeline, built the way `en_core_web_lg` relates to `en_core_web_md`: the recipe of [`id-core-web-md`](../id-core-web-md/) 0.2.0 with **a vector for each of the 500,000 most frequent words**, instead of 500,000 words sharing 20,000 rows. It sits next to the small and medium models and doesn't replace them.

**Version 0.1.1 is published on Hugging Face (the 0.1.0 models; 0.1.1 only lets several `id_core_web_*` packages load in one process): [this link](https://huggingface.co/firqaaa/id_core_web_lg)** (324 MB wheel, about the same speed as the small and medium models). Install:

```bash
pip install https://huggingface.co/firqaaa/id_core_web_lg/resolve/main/id_core_web_lg-0.1.1-py3-none-any.whl
```

## How it is built

- **Word vectors:** Indonesian fastText vectors (`cc.id.300`, trained on Common Crawl and Wikipedia by Facebook AI; CC BY-SA 3.0), the 500,000 most frequent words, not pruned (`spacy init vectors --truncate 500000`; 589 MB).
- **Pretrained tok2vec with the vectors:** `spacy pretrain` with the md model's config (`configs/pretrain-md.cfg`) and text (one pass over Wikipedia + truecased Indo4B), with these vectors as an extra input. Run on the Mac (Apple M3 Pro with `thinc-apple-ops`), about 2.2 h.
- **UD and NER:** trained with the vectors from that tok2vec, with md 0.2.0's configs and data (`configs/ud-udtok-md.cfg`, `configs/ner-udtok-md.cfg`).
- **The rest is shared with the small model:** tokenizer, lemma fallback and rules (v0.2 conventions).

`scripts/` and `corpus/` are symlinks into `../id-core-web-sm`, and `configs/` holds symlinks to `../id-core-web-md/configs`. The code, the training data, the configs and the frozen test sets are shared, while this folder keeps its own `training/`, `metrics/` and `assets/`. `assets/cc.id.300.vec.gz` is a local link to the md folder's download. Run the scripts from this folder with the small model's environment: `uv run --project ../id-core-web-sm python ...`.

The run names (`ud-mdt500k`, `ner-mdt500k`, `pipe-mdt500k`, and `mdp100k` for the 100,000-row table) date from when this was an experiment in the md folder. `metrics/seeds/pipe-mdp-s*.json` are links to md 0.2.0's 3-seed test metrics, the baseline of `test-lg`.

## Choosing the vector table (dev sets, then frozen tests)

`id_core_web_md` 0.2.0's vectors are pruned: the 500,000 most frequent words share 20,000 rows. Two larger tables were tried with the same recipe (`vectors`), each with its own pretrained tok2vec (one pass, on a Colab T4 and on the Mac): 100,000 rows (pruned the same way) and 500,000 rows (one vector per word, like `en_core_web_lg`). Dev sets, 3 seeds (`seeds-lg-p100k`, `seeds-lg-t500k`):

| | 0.2.0 (20k rows) | 100k rows | **500k rows** |
|---|---:|---:|---:|
| Pipeline size on disk | 54 MB | 146 MB | 605 MB |
| GSD dev UPOS / LAS | 93.03 / 75.12 | 93.13 / 75.28 | 93.10 / 74.88 |
| GSD dev sentence F | 87.43 | 87.31 | **89.48** |
| NER, LLM-annotated dev set | 75.02 | 76.80 | **77.22** |
| NER, human dev splits (average) | 77.75 | 79.16 | **79.87** |

Both were then scored once on the frozen tests (`test-lg`, [`metrics/seeds/summary-lg.md`](metrics/seeds/summary-lg.md)), 3 seeds:

| Test set | 0.2.0 | 100k rows | **500k rows** |
|---|---:|---:|---:|
| GSD LAS / sentence F | 76.21 / 87.03 | 76.01 / 86.73 | 75.86 / 88.16 |
| CSUI LAS / sentence F | 70.44 / 86.07 | 70.64 / 87.40 | 71.54 / 85.59 |
| PUD LAS / sentence F | 67.59 / 91.63 | 67.37 / 91.73 | 66.99 / 90.00 |
| NER-18, batches 1–2 / PUD (LLM-annotated) | 79.37 / 75.96 | 80.35 / 76.66 | **81.09 / 76.80** |
| NERGRIT / NER UI / NER UGM | 68.32 / 87.46 / 77.55 | 70.00 / 87.24 / 76.78 | 70.53 / 87.90 / 77.51 |
| Luthfi / NERP | 76.13 / 73.31 | 76.97 / 75.62 | 77.56 / 76.88 |
| Average of the five human NER sets | 76.55 | 77.32 | **78.08** |

- **NER improves with the number of vector rows**, on the dev sets and on the tests. The test gains are about two-thirds of the dev gains. With 500k rows every human-annotated test set holds or improves, and NERGRIT recovers what 0.2.0 lost.
- **Tagging and parsing don't change**: UPOS +0.1 to +0.3, LAS and sentence F move both ways within the seed spread.
- **Decision:** 100k rows gives about half the NER gain for a pipeline 3 times larger, so `id_core_web_md` stays at 0.2.0. 500k rows is released as a separate package, **`id_core_web_lg` 0.1.0**: seed 0 (`weasel run assemble-0.1.0`, `package`, `push-hf`; model card in `model-card/README.md`). Its scores match the seed-0 run exactly ([`metrics/v0.1.0/`](metrics/v0.1.0/)); same speed as md. Release against md 0.2.0: GSD / CSUI / PUD LAS 76.11 / 71.21 / 66.68 (76.15 / 69.82 / 66.84), NER-18 test 81.23 (79.16), PUD 76.64 (75.35), NERGRIT / NER UI / NER UGM / Luthfi / NERP 67.84 / 87.76 / 77.75 / 77.16 / 77.44 (67.96 / 87.51 / 78.23 / 75.46 / 74.00). The released seed is the lowest of the three on NERGRIT (3-seed mean 70.53).

## Commands

See `project.yml`:
- `vectors`: the 100,000- and 500,000-row vector tables (the pretraining runs themselves were started by hand, on Colab and the Mac);
- `seeds-lg-p100k`, `seeds-lg-t500k`: md 0.2.0's recipe with each table and its own pretrained tok2vec, 3 seeds, scored on the dev sets;
- `test-lg`: frozen tests for both, against md 0.2.0;
- `assemble-0.1.0`, `release-0.1.1`, `package`, `push-hf`: build and publish a release (`vars.version`). The model card is in `model-card/README.md`.

# id-core-web-md

A medium-size Indonesian spaCy pipeline, built the way `en_core_web_md` relates to `en_core_web_sm`: the same components as [`id-core-web-sm`](../id-core-web-sm/), plus **static word vectors**. It is an experiment next to the small model, which stays the default.

Not published yet.

## How it is built

- **Word vectors:** Indonesian fastText vectors (`cc.id.300`, trained on Common Crawl and Wikipedia by Facebook AI; CC BY-SA 3.0), pruned like `en_core_web_md`. The 500,000 most frequent words map onto 20,000 vector rows (`spacy init vectors --truncate 500000 --prune 20000`; 39 MB).
- **NER:** trained with the vectors (`configs/ner-udtok-md.cfg`, `include_static_vectors = true`) on the data of `id_core_news_sm` 0.6.1: the older NER sets plus 6,675 Claude-annotated sentences.
- **Tagging, lemmas, parsing:** the UD model of `id_core_news_sm` 0.6.1, unchanged. It was pretrained without vectors, and with vectors but without pretraining it parsed worse (below).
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
- **Next:** score the hybrid once on the frozen test sets. If it holds up, release it as `id_core_news_md`. Pretraining again with vectors (on Colab) could also help the UD part later.

The frozen test sets have not been scored for the medium model yet.

## Commands

See `project.yml`: `vectors` (prune the downloaded vectors), `seeds-md` (train the NER and UD models with vectors, 3 seeds) and `hybrid-md` (assemble the hybrid with the small model's UD models and score the dev sets).

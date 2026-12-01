# id-core-web-md

A medium-size Indonesian spaCy pipeline, built the way `en_core_web_md` relates to `en_core_web_sm`: the same components as [`id-core-web-sm`](../id-core-web-sm/), plus **static word vectors**. It sits next to the small model and doesn't replace it.

**Version 0.1.0 is published on Hugging Face: [this link](https://huggingface.co/firqaaa/id_core_news_md)** (34.8 MB wheel, about the same speed as the small model). Install:

```bash
pip install https://huggingface.co/firqaaa/id_core_news_md/resolve/main/id_core_news_md-0.1.0-py3-none-any.whl
```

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
- **Released as 0.1.0:** the hybrid, seed 0 (`weasel run assemble-0.1.0`, `package`, `push-hf`). Its scores match the seed-0 run exactly, and its UD scores equal `id_core_news_sm` 0.6.1's ([`metrics/v0.1.0/`](metrics/v0.1.0/)). Release against release: NER-18 test 78.32 (sm 0.6.1: 76.67), PUD 73.84 (70.56), NERGRIT / NER UI / NER UGM / Luthfi / NERP 69.34 / 88.10 / 76.98 / 74.49 / 73.35 (68.00 / 84.24 / 76.34 / 72.57 / 73.97).
- **Next:** pretraining again with vectors (on Colab) could also help the UD part.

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

## Commands

See `project.yml`:
- `vectors`: prune the downloaded vectors;
- `seeds-md`: train the NER and UD models with vectors, 3 seeds;
- `hybrid-md`: assemble the hybrid with the small model's UD models and score the dev sets;
- `assemble-0.1.0`, `package`, `push-hf`: build and publish the release. The model card is in `model-card/README.md`.

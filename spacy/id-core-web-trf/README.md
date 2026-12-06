# id-core-web-trf

An Indonesian transformer spaCy pipeline, built the way `en_core_web_trf` relates to `en_core_web_sm`. All trained components share one transformer and are trained on the data of [`id-core-web-sm`](../id-core-web-sm/) 0.6.1. It sits next to the small model and doesn't replace it: **NER is much better, tagging, lemmas and parsing are worse**, and it is about 6 times slower on CPU.

**Version 0.1.1 is published on Hugging Face (the 0.1.0 models; 0.1.1 only lets several `id_core_web_*` packages load in one process): [this link](https://huggingface.co/firqaaa/id_core_web_trf)** (414 MB wheel, ~2.7k words/s on an Apple M3 Pro CPU). Install:

```bash
pip install https://huggingface.co/firqaaa/id_core_web_trf/resolve/main/id_core_web_trf-0.1.1-py3-none-any.whl
```

The Hugging Face repo was `firqaaa/id_core_news_trf`, which held an older, unrelated model from 2024 (0.0.4, spaCy 3.7). It was renamed on 2026-12-04. Its wheel is still in the repo, and the old address redirects.

## How it is built

- **Config:** spaCy's quickstart config for Indonesian (accuracy, GPU, transformer `indolem/indobert-base-uncased`), as given in [`configs/trf-base.cfg`](configs/trf-base.cfg), filled with `spacy init fill-config` (spacy-transformers 2.0.3) into [`configs/trf.cfg`](configs/trf.cfg). The tagger is removed, because the UD treebanks use different XPOS tagsets, so there is nothing to train it on.
- **Data:** one corpus for all components, `corpus/quickstart` from [docs/15](../id-core-web-sm/docs/15-quickstart-config.md): UD GSD + CSUI train and the IDN Tagged Corpus (POS only), plus the NER data of `id_core_web_sm` 0.6.1. The dev set is GSD dev plus the LLM-annotated NER dev set.
- **Training:** on a Colab T4 (`colab/`). Seed 0, early stopping after 1,600 steps without improvement. The best checkpoint was step 11,400 of 13,000, after about 3.5 h and 4.6 compute units.
- **Release:** the trained model is wrapped in the small model's tokenizer, lemma fallback and rules v0.2 (`scripts/wrap_quickstart.py`), which was better on the dev sets than the model as trained.

`scripts/` and `corpus/` are symlinks into `../id-core-web-sm`. The code, the training data and the frozen test sets are shared, while this folder keeps its own `training/`, `metrics/` and `packages/`. Run everything from this folder with the small model's environment plus spacy-transformers: `uv run --project ../id-core-web-sm --with "spacy-transformers==2.0.3" python ...`.

## Reproduce

```bash
# on Colab (from ../id-core-web-sm, which has the colab CLI in its pixi environment)
tar -chf trf-data.tar -C corpus/quickstart train dev
pixi run colab new --gpu T4 -s trf
#   upload configs/trf.cfg, colab/setup_trf.sh and trf-data.tar to /content/trf (trf.cfg, setup_trf.sh, data.tar), then run
#   `setsid nohup bash setup_trf.sh 0 trf-s0 > setup.log 2>&1 &` there, with colab/rx.sh (`colab ssh` is refused)
pixi run ../id-core-web-trf/colab/fetch_trf.sh trf trf-s0 ../id-core-web-trf/training/trf-s0  # copies checkpoints; keep the Mac awake
pixi run colab stop -s trf

# on the Mac (from this folder)
./score_dev.sh training/trf-s0/model-best step11400   # dev sets -> metrics/dev-step11400/
./release.sh training/trf-s0/model-best 0.1.0         # build + frozen tests, once -> metrics/v0.1.0/
uv run --project ../id-core-web-sm --with "spacy-transformers==2.0.3" python scripts/package_hf.py build training/id_core_web_trf-0.1.0 0.1.0 metrics/v0.1.0/pipeline-gsd-test.json --name core_web_trf
python model-card/make_index.py 0.1.0                 # model-index front matter from metrics/v0.1.0
uv run --project ../id-core-web-sm --with "spacy-transformers==2.0.3" python scripts/package_hf.py push training/id_core_web_trf-0.1.0 0.1.0 firqaaa/id_core_web_trf model-card/README.md --name core_web_trf

# 0.1.1: the 0.1.0 pipeline unchanged, with the fixed bundled code (components registered once,
# so several id_core_web_* packages can be imported in one process); scores of 0.1.0
cp -R training/id_core_web_trf-0.1.0 training/id_core_web_trf-0.1.1
uv run --project ../id-core-web-sm --with "spacy-transformers==2.0.3" python scripts/package_hf.py build training/id_core_web_trf-0.1.1 0.1.1 metrics/v0.1.0/pipeline-gsd-test.json --name core_web_trf
uv run --project ../id-core-web-sm --with "spacy-transformers==2.0.3" python scripts/package_hf.py push training/id_core_web_trf-0.1.1 0.1.1 firqaaa/id_core_web_trf model-card/README.md --name core_web_trf
```

## Dev sets (seed 0)

"Wrapped" is the release form: the small model's tokenizer, lemma fallback and rules around the trained components. `id_core_web_sm` 0.6.1 is scored with the same commands (`pipe-sm061-s0` in docs/15, the released seed).

| Dev set | `sm` 0.6.1 | trf, as trained | **trf, wrapped (0.1.0)** |
|---|---:|---:|---:|
| GSD dev UPOS | **92.94** | 89.81 | 89.89 |
| Morph | **94.22** | 91.60 | 91.76 |
| Lemma | **96.46** | 90.05 | 91.81 |
| UAS | **83.20** | 79.57 | 82.36 |
| LAS | **74.59** | 70.18 | 71.62 |
| Sentence F | **89.03** | 86.18 | 86.21 |
| NER, LLM-annotated dev set | 73.60 | 83.68 | **83.86** |
| NER, human dev splits: NERGRIT / NER UI / NER UGM / NERP | 71.03 / 85.15 / 75.74 / 75.23 | **82.11 / 91.95 / 78.73 / 83.89** | 81.99 / **91.95 / 78.73** / 83.83 |
| NER, human dev average | 76.79 | **84.17** | 84.12 |

Earlier checkpoints (`metrics/dev-step4200`, `-step7600`, `-step9000`) show the same picture throughout training: NER is ahead from the start, and the gap in tagging, lemmas and parsing narrows but does not close.

## Frozen test sets (0.1.0, scored once)

| Test set | `sm` 0.6.1 | **trf 0.1.0** |
|---|---:|---:|
| GSD UPOS / case-insensitive lemma / LAS / sentence F | **93.30 / 97.92 / 75.40 / 88.42** | 91.02 / 94.32 / 73.52 / 86.11 |
| CSUI UPOS / case-insensitive lemma / LAS | **94.55 / 96.83 / 68.89** | 92.16 / 92.77 / 66.95 |
| CSUI sentence F | 85.44 | **87.12** |
| PUD UPOS / case-insensitive lemma | **93.16 / 92.09** | 91.81 / 89.61 |
| PUD LAS / sentence F | 66.82 / 90.79 | **67.79 / 93.46** |
| NER-18 batches 1–2, 18 labels (LLM-annotated, not human-verified) | 76.67 | **86.06** |
| NER-18 PUD, translated (LLM-annotated, not human-verified) | 70.56 | **81.15** |
| NERGRIT / NER UI / NER UGM | 68.00 / 84.24 / 76.34 | **78.69 / 91.35 / 81.37** |
| Luthfi / NERP | 72.57 / 73.97 | **83.24 / 81.69** |
| Average of the five human sets | 75.02 | **83.27** |
| Speed (words/s, Mac CPU) / wheel size | **~17k / 14.0 MB** | ~2.7k / 414 MB |

One run, so differences of 1–2 points on a single NER set are within seed noise (docs/07). The NER gains are far larger than that, as are the losses in UPOS and lemma on GSD and CSUI.

Known lemma problems: some affixed verbs stay unlemmatized (`meresmikan`; the small model gives `resmi`), and the clitic `nya` sometimes gets an empty lemma (29 of about 41,000 test tokens). `nya` is a seen word, so the lemma fallback does not touch it.

## A cased base model: XLM-R (not adopted)

`indobert-base-uncased` lowercases its input, which was the likely cause of the losses in tagging and lemmas. All IndoBenchmark IndoBERT models (`indobert-base-p1`, `-p2`, `-large-p1`) and NusaBERT are uncased too, so the cased candidate was `FacebookAI/xlm-roberta-base` ([`configs/trf-xlmr.cfg`](configs/trf-xlmr.cfg): only the transformer name changes). Seed 0, best checkpoint step 8,200 of 9,800, about 4 h on a Colab T4.

| Dev set, wrapped | XLM-R | IndoLEM (0.1.0) |
|---|---:|---:|
| GSD dev UPOS / Morph | **91.56 / 92.65** | 89.89 / 91.76 |
| Lemma | 91.40 | **91.81** |
| UAS / LAS | 81.31 / 71.55 | **82.36 / 71.62** |
| Sentence F | 85.42 | **86.21** |
| NER, LLM-annotated dev set | **84.15** | 83.86 |
| NER, human dev average | 83.05 | **84.12** |
| NERGRIT dev | 78.59 | **81.99** |
| Model size | 1.1 GB | **427 MB** |

Cased input helps tagging (+1.7 UPOS) but not lemmas (−0.4) or parsing, and NER on the human dev splits is worse (−1.1, NERGRIT −3.4). Not better overall, so it was not released and its frozen tests were not scored. The remaining gap to the small model in lemmas and parsing is more likely from the recipe than from casing: `id_core_web_sm` trains its UD components separately, on its own tokenizer's segmentation, from a pretrained tok2vec.

## A POS-tuned Indonesian RoBERTa (not adopted)

[`w11wo/indonesian-roberta-base-posp-tagger`](https://huggingface.co/w11wo/indonesian-roberta-base-posp-tagger) is `flax-community/indonesian-roberta-base` (cased, MIT) fine-tuned for POS tagging on IndoNLU's POSP ([`configs/trf-posp.cfg`](configs/trf-posp.cfg): only the transformer name changes). Seed 0, best checkpoint step 9,800 of 11,400, about 3.4 h on a Colab T4.

**Overlap with our evaluation data.** POSP and NERP come from the same news corpus (IndoNLU ships the same `vocab.txt` for both). Matching lowercased word sequences, the POSP train and valid splits, which the tagger was tuned on, contain:

| Our set | Sentences also in POSP train/valid |
|---|---:|
| NERP dev split | 806 / 806 (all) |
| NER UGM test | 148 / 469 (32%) |
| NERP test | 76 / 840 (9%); all 840 are in some POSP split |
| NER UGM dev | 63 / 178 (35%) |
| UD GSD/CSUI/PUD test, GSD dev; NERGRIT, NER UI, Luthfi, NER-18 test and dev | 0 |

The tagger saw this text with POS tags only, not entity labels, but it breaks the rule that test text stays out of all training data. So the dev comparison leaves out the NERP dev split; frozen-test scores for NERP and NER UGM would have to be reported separately (they were not scored, see below).

| Dev set, wrapped | POSP tagger | IndoLEM (0.1.0) |
|---|---:|---:|
| GSD dev UPOS / Morph / Lemma | **91.60 / 92.79 / 92.58** | 89.89 / 91.76 / 91.81 |
| UAS / LAS | 80.81 / 70.59 | **82.36 / 71.62** |
| Sentence F | 81.60 | **86.21** |
| NER, LLM-annotated dev set | **84.41** | 83.86 |
| NER, human dev splits: NERGRIT / NER UI / NER UGM | 79.52 / **92.88** / 76.92 | **81.99** / 91.95 / **78.73** |
| NER, human dev average without NERP | 83.11 | **84.22** |
| NERP dev (overlapping text, for reference only) | 82.57 | 83.83 |
| Model size | 484 MB | **427 MB** |

The best of the three bases for tagging and lemmas (+1.7 UPOS, +0.8 lemma over IndoLEM), but worse at parsing (−1.0 LAS), sentence segmentation (−4.6) and NER on human-annotated data (−1.1). Seeing the NERP text did not help on NERP dev. Not better overall, so not released; frozen tests not scored. Scores: [`metrics/dev-posp-step9800/`](metrics/dev-posp-step9800/).

## Files

| Path | What |
|---|---|
| `configs/trf-base.cfg` | spaCy's quickstart config as generated (partial) |
| `configs/trf.cfg` | Filled, tagger removed: the 0.1.0 config |
| `configs/trf-xlmr.cfg` | The same with `xlm-roberta-base` |
| `configs/trf-posp.cfg` | The same with `w11wo/indonesian-roberta-base-posp-tagger` |
| `colab/setup_trf.sh` | On the VM: installs spaCy 3.8.18 / Thinc 8.3.14 / spacy-transformers 2.0.3 and starts `spacy train` detached. It always trains `trf.cfg`, so a different config is uploaded under that name. |
| `colab/rx.sh` | Runs a shell command on a Colab session through `colab exec`, with a hard time limit |
| `colab/fetch_trf.sh` | On the Mac: copies the log every 5 min and model-best at most every 30 min; at the end copies model-best and model-last |
| `score_dev.sh` | Dev-set scores, as trained and wrapped → `metrics/dev-TAG/` |
| `release.sh` | Builds `training/id_core_web_trf-VERSION` and scores the frozen tests → `metrics/vVERSION/` |
| `model-card/` | The Hugging Face model card; `make_index.py` writes its model-index front matter from the metrics |

# SetFit text classification for Indonesian

The [SetFit](https://arxiv.org/abs/2209.11055) few-shot setup, run on native Indonesian classification benchmarks from IndoNLU and IndoLEM instead of machine-translated English data. Each run's score is set against the fine-tuned IndoBERT scores that the benchmarks' papers report on their full training sets.

The earlier models [`firqaaa/indo-setfit-bert-base-p1`](https://huggingface.co/firqaaa/indo-setfit-bert-base-p1), [`-p2`](https://huggingface.co/firqaaa/indo-setfit-bert-base-p2) and [`-p3`](https://huggingface.co/firqaaa/indo-setfit-bert-base-p3) (2024) were trained on translated SST-2, SST-5 and emotion data that is no longer available. This experiment replaces that data. The 500-shot runs use those models' training settings.

## Language and data

- **Language:** Indonesian (`id`)
- **Data:** downloaded at run time from the benchmarks' GitHub repositories, pinned to a commit. Nothing is stored here.

| Task | Source | Classes | Train / dev / test | Text |
|---|---|---|---|---|
| SmSA | [IndoNLU](https://github.com/IndoNLP/indonlu/tree/ce728f6926a36174b9923dfe49d6a6839b6e9bb7/dataset/smsa_doc-sentiment-prosa) | positive, negative, neutral | 11,000 / 1,260 / 500 | Reviews and comments |
| EmoT | [IndoNLU](https://github.com/IndoNLP/indonlu/tree/ce728f6926a36174b9923dfe49d6a6839b6e9bb7/dataset/emot_emotion-twitter) | anger, fear, happy, love, sadness | 3,521 / 440 / 440 | Tweets |
| IndoLEM sentiment | [IndoLEM](https://github.com/indolem/indolem/tree/777fdc680cfa85243f08e60045e3d34ca49756ed/sentiment/data) | negative (0), positive (1) | 5 folds of 3,638-3,645 / 399 / 1,004-1,011 | Tweets and hotel reviews |

- **EmoT test size:** the IndoNLU paper gives 442 test rows, but the released file has 440.
- **IndoLEM labels:** the paper doesn't say which label is which. The data shows 0 = negative: the hotel complaints are all 0.
- **IndoLEM duplicates:** each fold has about 33 texts in both its train and test splits, from duplicates in the source data. They are left as they are, so the scores stay comparable with the paper.
- **Class imbalance:** the full training sets are imbalanced (SmSA neutral 1,148 of 11,000; IndoLEM positive about 30%). The training samples drawn here are balanced; the test sets are not.

**Licenses.**
- **IndoNLU:** the code repository is Apache-2.0 on GitHub, though its README badge says MIT. Its datasets come from other sources (SmSA from Prosa) and may have their own terms.
- **IndoLEM:** the repository has no license file.
- **Before publishing:** check both before publishing any model or dataset built from them.

## Source

- **Paper:** Tunstall et al. 2022, *Efficient Few-Shot Learning Without Prompts*
- **Reference code:** [`scripts/setfit/run_fewshot.py`](https://github.com/huggingface/setfit/blob/main/scripts/setfit/run_fewshot.py) (few-shot settings and seeds), with `setfit==1.2.0`
- **Comparison scores:**
  - IndoNLU: Wilie et al. 2020, Table 5, IndoBERT-base phase one, macro F1.
  - IndoLEM: Koto et al. 2020, Table 5, IndoBERT, F1 over 5 folds.
- **Bodies:**
  - [`firqaaa/indo-sentence-bert-base`](https://huggingface.co/firqaaa/indo-sentence-bert-base) (see [sentence-bert/](../sentence-bert/)).
  - Baseline: [`indobenchmark/indobert-base-p1`](https://huggingface.co/indobenchmark/indobert-base-p1) with mean pooling, to show what the Sentence-BERT training adds.

## Result

The few-shot runs are done: 120 runs on 2026-12-06/07, on an Apple M3 Pro (MPS). The 500-per-class runs are postponed (see below).

- **Code:** commit [`a5ba60c`](https://github.com/kaakkkaaaa/models/tree/a5ba60cefefe78e826293bf25f5c401c021cb183/setfit-classification/training). Commit `505cd16` later moved the data loading into `data.py` without changing it.
- **Libraries:** Python 3.13.7, `setfit` 1.2.0, `sentence-transformers` 6.3.0, `transformers` 5.26.0, `torch` 2.15.0, `datasets` 5.2.0, `scikit-learn` 1.9.1.
- **Training time:** 4.6 hours in total.

Test F1 × 100, mean ± standard deviation over 10 seeds. F1 is each benchmark's own metric: macro F1 for SmSA and EmoT, and F1 of the positive class for IndoLEM.

| Task | Per class | Sentence-BERT body | IndoBERT baseline | Fine-tuned IndoBERT-base, full data (paper) |
|---|---:|---:|---:|---:|
| SmSA | 8 | 61.5 ± 8.1 | 58.7 ± 7.9 | 87.73 |
| SmSA | 64 | 79.5 ± 2.4 | 80.2 ± 2.5 | 87.73 |
| EmoT | 8 | 49.3 ± 2.8 | 48.7 ± 4.0 | 75.48 |
| EmoT | 64 | 63.2 ± 1.9 | 64.7 ± 1.7 | 75.48 |
| IndoLEM sentiment | 8 | 58.7 ± 4.1 | 58.3 ± 4.0 | 84.13 |
| IndoLEM sentiment | 64 | 71.1 ± 2.7 | 72.7 ± 1.9 | 84.13 |

- **Sentence-BERT body vs baseline:** the Sentence-BERT body is [`firqaaa/indo-sentence-bert-base`](https://huggingface.co/firqaaa/indo-sentence-bert-base). The baseline is [`indobenchmark/indobert-base-p1`](https://huggingface.co/indobenchmark/indobert-base-p1) with mean pooling. The two bodies train on the same examples for each seed, so the runs can be compared seed by seed:

  | Task | Per class | Sentence-BERT minus baseline | Seeds where Sentence-BERT is ahead |
  |---|---:|---:|---:|
  | SmSA | 8 | +2.8 ± 6.4 | 5 of 10 |
  | SmSA | 64 | -0.6 ± 2.5 | 4 of 10 |
  | EmoT | 8 | +0.6 ± 4.1 | 7 of 10 |
  | EmoT | 64 | -1.5 ± 2.2 | 2 of 10 |
  | IndoLEM sentiment | 8 | +0.4 ± 2.7 | 4 of 10 |
  | IndoLEM sentiment | 64 | -1.7 ± 2.1 | 2 of 10 |

  The Sentence-BERT training does not help here. At 8 per class it is slightly ahead on average, but by less than the seed-to-seed spread. At 64 per class the baseline is level or ahead on every task, and ahead in 8 of 10 seeds on EmoT and IndoLEM.
- **Against the paper:** the paper scores come from fine-tuning on every training example; SetFit sees 8 or 64 per class, which is 0.2-9% of the data. The best few-shot score reaches about 91% of the paper's score on SmSA, 86% on EmoT and 86% on IndoLEM. The comparison shows how much of the full-data score a small labelled sample recovers; it is not a like-for-like contest.
- **SmSA dev and test:** SmSA scores higher on dev than on test (8 per class: 74.5 vs 61.5 with the Sentence-BERT body). On EmoT dev is about 2 points higher, and on IndoLEM it is 1-4 points lower. No run is selected on dev, so the gap is not overfitting to dev.

Dev scores, from `python summarize.py runs.nosync --split dev`:

| Task | Per class | Sentence-BERT body | IndoBERT baseline |
|---|---:|---:|---:|
| SmSA | 8 | 74.5 ± 3.7 | 75.9 ± 4.6 |
| SmSA | 64 | 84.1 ± 0.8 | 85.0 ± 1.1 |
| EmoT | 8 | 51.3 ± 3.4 | 48.3 ± 4.1 |
| EmoT | 64 | 65.5 ± 1.3 | 65.3 ± 1.8 |
| IndoLEM sentiment | 8 | 57.5 ± 3.6 | 56.7 ± 2.6 |
| IndoLEM sentiment | 64 | 67.4 ± 4.2 | 69.7 ± 4.6 |

`training/run_all.sh` writes the full table, with macro F1 and accuracy, to `training/runs.nosync/results.md`.

## Settings

| | Few-shot (8, 64 per class) | 500 per class |
|---|---|---|
| Follows | SetFit paper (`run_fewshot.py`) | `indo-setfit-bert-base-p2`/`-p3` model cards |
| Pairs | 20 per example (`num_iterations=20`) | Every pair, oversampled |
| Batch, epochs | 16, 1 | 128, 1 |
| Max length | 256 | 512 |
| Body learning rate | 2e-5 | 2e-5 |
| Head | Logistic regression | Logistic regression |
| Runs | Seeds 0-9 | Seed 42; IndoLEM: one run per fold |

- **Seeds:** the seed draws the training examples and seeds training.
- **IndoLEM folds:** in the few-shot runs, the fold is `seed % 5`, so each fold is used twice.
- **Selection:** nothing is selected on the dev or test split; dev scores are reported alongside.

**Run sizes.** 500 examples per class gives the following steps at batch 128:

| Task | Pairs | Steps |
|---|---:|---:|
| SmSA | 1.5M | 11,719 |
| EmoT | 5.0M | 39,063 (the same as `-p2`) |
| IndoLEM | 500k | 3,907 per fold |

The few-shot runs are small: 8-shot SmSA is 60 steps, and the largest, 64-shot EmoT, is 800. In total there are 120 few-shot runs (2 bodies × 3 tasks × 2 sizes × 10 seeds) and 14 runs at 500 per class.

## Layout

Every script is in [training/](training/):

| File | Where | Contents |
|---|---|---|
| [data.py](training/data.py) | Mac or VM | Downloads and checks the three tasks at pinned commits. Run on its own to print split sizes and label counts: `python data.py [smsa emot indolem] [--fold N]` |
| [train_setfit.py](training/train_setfit.py) | Mac or VM | Trains one run and scores it on dev and test: `--task {smsa,emot,indolem} --shots N --seed S [--base MODEL] --out DIR` |
| [run_all.sh](training/run_all.sh) | Mac or VM | Every run, skipping finished ones, then the summary. Configure with `OUT`, `STAGE` (`fewshot`, `500`, `all`), `BODIES`, `TASKS`, `SEEDS`, `SAVE=1`, `EXTRA` |
| [summarize.py](training/summarize.py) | Mac or VM | Mean ± std per task, size and body from the `result.json` files, next to the paper score |
| [colab_500.sh](training/colab_500.sh) | Mac | Drives the 500-per-class runs on Colab: `up [GPU]`, `upload`, `start`, `log`, `watch`, `models`, `restore`, `down` |
| [setup_500.sh](training/setup_500.sh) | Colab VM | Installs `setfit` 1.2.0 with the same `sentence-transformers` and `transformers` as the Mac runs (keeping Colab's torch), records versions and GPU in `versions.txt`, and starts `run_all.sh` with `STAGE=500` in the background |

```bash
pip install "setfit==1.2.0"
cd setfit-classification/training
python data.py                       # check the data
STAGE=fewshot ./run_all.sh           # 120 small runs
python summarize.py runs.nosync --split dev
```

Runs go to `training/runs.nosync/` by default: the `.nosync` name keeps iCloud from syncing or evicting them, as in the spaCy training folders. Nothing is pushed to the Hub.

The scripts were tested on 2026-12-06 with Python 3.13, `setfit` 1.2.0, `sentence-transformers` 6.3.0, `transformers` 5.26.0 and `torch` 2.15.0. The test used short runs of every path: both bodies, few-shot and oversampling, an IndoLEM fold, saving and reloading a model, and the summary. `colab_500.sh` was tested against a stand-in for the Colab CLI.

### The 500-per-class runs: postponed

A first attempt on a Colab T4 (2026-12-06) showed that the p-models' recipe does not fit there:

- **Memory:** batch 128 means 256 texts per step. That ran out of the T4's 14.5 GB on the second step in full precision, and on the fourth with mixed precision (`--amp`). The texts are short (99% under 90 tokens, the longest 185), so the batch size, not the text length, is the cause.
- **Speed:** 3.6 seconds per step with `--amp`, so EmoT alone (39,063 steps) would take about 39 hours.

The options, to decide before rerunning:

| Option | GPU | Notes |
|---|---|---|
| 20 pairs per example, batch 16 | T4 | The few-shot sampling at 500 per class (the ABSA full runs used 10 pairs). Minutes per run, but not the p-models' recipe |
| Every pair, batch 128, full precision | A100 | The p-models' recipe. Needs a short speed test first, to price all 14 runs |
| Every pair, batch 32 | T4 | 562,500 steps over the 14 runs, about 3-6 days by estimate. EmoT alone would outlast a Colab session, and runs can't resume mid-way |

To run on Colab, driven from the Mac with the Colab CLI (`pip install "google-colab-cli==0.8.1"`, Python 3.12+):

```bash
cd setfit-classification/training
./colab_500.sh up A100                  # or T4, L4
./colab_500.sh upload                   # data.py, train_setfit.py, run_all.sh, summarize.py, setup_500.sh
SAVE=1 ./colab_500.sh start             # EXTRA="--amp", "--num-iterations 20 --batch 16", ... are passed to every run
caffeinate -is ./colab_500.sh watch     # copies results to training/runs.nosync every 5 minutes
./colab_500.sh models                   # only with SAVE=1: copy the models (about 500 MB each)
./colab_500.sh down                     # stop billing
```

- **Keep the Mac awake.** Colab sessions are reclaimed when the Mac idle-sleeps, which is why `watch` runs under `caffeinate -is`.
- **Losing a session costs only unfinished runs.** `watch` copies each finished `result.json` to the Mac. After a lost session, run `up`, `upload`, `restore` (sends those results back, so they are skipped) and `start`.
- **Speed and cost.** Check the speed with `log` after starting: the progress bar shows seconds per step. A T4 costs about 1.24 compute units per hour.

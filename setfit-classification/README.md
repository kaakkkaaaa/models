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

Not run yet. `training/run_all.sh` writes the table to `runs.nosync/results.md`. Copy it here together with the commit and the library versions it was run with.

| Task | Fine-tuned IndoBERT-base, full data (paper) | Metric |
|---|---:|---|
| SmSA | 87.73 | macro F1 |
| EmoT | 75.48 | macro F1 |
| IndoLEM sentiment | 84.13 | F1 of the positive class, mean of 5 folds |

The paper scores use every training example and full fine-tuning. SetFit sees 8, 64 or 500 per class, so the comparison shows how much of that score a small labelled sample recovers. It is not a like-for-like contest.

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

| File | Contents |
|---|---|
| [training/train_setfit.py](training/train_setfit.py) | Train and score one run: `--task {smsa,emot,indolem} --shots N --seed S [--base MODEL] --out DIR` |
| [training/run_all.sh](training/run_all.sh) | Every run, skipping finished ones, then the summary. Configure with `OUT`, `STAGE` (`fewshot`, `500`, `all`), `BODIES`, `TASKS`, `SEEDS`, `SAVE=1`, `EXTRA` |
| [training/summarize.py](training/summarize.py) | Mean ± std per task, size and body from the `result.json` files, next to the paper score |

```bash
pip install "setfit==1.2.0"
cd setfit-classification/training
STAGE=fewshot ./run_all.sh          # 120 small runs
STAGE=500 SAVE=1 ./run_all.sh       # 14 long runs, keeping the models
python summarize.py runs.nosync --split dev
```

Runs go to `training/runs.nosync/` by default: the `.nosync` name keeps iCloud from syncing or evicting them, as in the spaCy training folders. `train_setfit.py` only writes to `--out`; nothing is pushed to the Hub. The pipeline was tested on 2026-12-06 with Python 3.13, `setfit` 1.2.0, `sentence-transformers` 6.3.0, `transformers` 5.26.0 and `torch` 2.15.0. The test used short runs of every path: both bodies, few-shot and oversampling, an IndoLEM fold, saving and reloading a model, and the summary.

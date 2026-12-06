# training/

`train_sbert.py` trains a Sentence-BERT model the way [`firqaaa/indo-sentence-bert-base`](https://huggingface.co/firqaaa/indo-sentence-bert-base) was trained, starting from [`indobenchmark/indobert-base-p1`](https://huggingface.co/indobenchmark/indobert-base-p1).

**This is a reconstruction.** The script that trained the published model (September 2022, sentence-transformers 2.2.2) was not kept. This one was rebuilt on 2026-12-06 from the model's config files and the training section of its model card, using the current `SentenceTransformerTrainer` API. It is not guaranteed to reproduce the published weights, and the training data is unknown (see below).

The script only writes to `--out`. It never pushes to the Hugging Face Hub.

## Setup

Python 3.13. These versions were tested with short runs (64 NLI triplets and 40 pairs, training and saving included):

```bash
pip install "sentence-transformers==6.3.0" "transformers==5.26.0" "torch==2.15.0" "datasets==5.2.0" accelerate
```

The 6.x import paths (`sentence_transformers.sentence_transformer.*`) are used, so sentence-transformers 5.x and older won't run the script.

## Data

The model card names the loss and the data loader but not the dataset. MultipleNegativesRankingLoss with `NoDuplicatesDataLoader` is the setup of the SBERT example [`training_nli_v2.py`](https://github.com/UKPLab/sentence-transformers/blob/v2.2.2/examples/training/nli/training_nli_v2.py), which trains on (anchor, positive, hard negative) triplets built from NLI data. The script accepts two formats:

| `--format` | Input | What the script does |
|---|---|---|
| `nli` | `premise`, `hypothesis`, `label` columns (names can be changed with `--premise`, `--hypothesis`, `--label`) | Builds triplets as `training_nli_v2.py` does: each pair is recorded in both directions, and every sentence with an entailment and a contradiction partner gives (sentence, entailment, contradiction) and (entailment, sentence, contradiction) |
| `pairs` | Columns already in (anchor, positive) or (anchor, positive, negative) order | Uses the first two or three columns as they are |

`--data` takes a Hub dataset id or one or more local files (`.csv`, `.tsv`, `.json`, `.jsonl`, `.parquet`). NLI labels default to `0` = entailment and `2` = contradiction, as in SNLI, MNLI and IndoNLI. `--entailment-label` and `--contradiction-label` take any other id or string, and the English strings `entailment` and `contradiction` always match.

The script prints the number of batches per epoch next to the published model's 19,644 (about 314k training examples), so you can tell how close your data is in size.

## Usage

```bash
# NLI data, label ids 0 = entailment and 2 = contradiction
python train_sbert.py --data nli_train.jsonl --format nli --out runs/indo-sbert-base

# string labels
python train_sbert.py --data nli_train.csv --format nli \
    --entailment-label Berhubungan --contradiction-label Kontradiktif --out runs/indo-sbert-base

# local triplets
python train_sbert.py --data triplets.jsonl --format pairs --out runs/indo-sbert-base

# smoke test
python train_sbert.py --data nli_train.jsonl --format nli --out runs/smoke --epochs 1 --max-samples 64
```

[IndoNLI](https://huggingface.co/datasets/afaji/indonli) can't be passed as a Hub id: it is a script-based dataset, which `datasets` 4 and later no longer load. Its training split (about 10k pairs) would also give far fewer triplets than the published model saw.

| Argument | Default | Meaning |
|---|---|---|
| `--data FILE_OR_ID...` | required | Hub dataset id, or local files |
| `--format` | required | `nli` or `pairs` |
| `--config`, `--split` | none, `train` | Hub dataset config and split |
| `--out DIR` | required | Output folder |
| `--base` | `indobenchmark/indobert-base-p1` | Starting model |
| `--max-seq-length` | 512 | Tokens per text |
| `--epochs` | 5 | Epochs |
| `--batch` | 16 | Batch size |
| `--lr` | 2e-5 | Learning rate |
| `--warmup-steps` | 9930 | Linear warmup steps |
| `--warmup-ratio` | none | Use a share of all steps for warmup instead, e.g. `0.1` |
| `--seed` | 42 | Seed for triplet sampling, shuffling and training |
| `--fp16` | off | Mixed precision. The published model was trained without it |
| `--max-samples N` | all | Use only N training examples, for quick tests |

## Settings: known and assumed

| Setting | Value | Basis |
|---|---|---|
| Base model | `indobenchmark/indobert-base-p1` | `_name_or_path` in `config.json` and `tokenizer_config.json` |
| Architecture | Transformer (max length 512) + mean pooling, 768 dimensions | `sentence_bert_config.json`, `1_Pooling/config.json` |
| Loss | MultipleNegativesRankingLoss, scale 20, cosine similarity | Model card |
| Batching | `NoDuplicatesDataLoader`, batch 16, 19,644 batches per epoch | Model card. Here: the `NO_DUPLICATES` batch sampler, with the last incomplete batch dropped |
| Optimizer | AdamW, lr 2e-5, weight decay 0.01, max grad norm 1 | Model card |
| Schedule | WarmupLinear, 9,930 warmup steps, 5 epochs | Model card. `training_nli_v2.py` would give 9,822 (10% of 19,644 × 5), so the original script computed warmup differently |
| Evaluation | None during training | Model card (`evaluator: NoneType`) |
| Training data | Unknown | Not named anywhere. About 314k examples |
| Seed, AMP | 42, off | Assumed (AMP off is the `fit()` default) |

## Output

```
OUT/
├── checkpoints/   the last epoch's Trainer checkpoint
└── final/         the trained SentenceTransformer, loadable with SentenceTransformer("OUT/final")
```

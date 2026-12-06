# training/

`train_dpr.py` trains a DPR question encoder and context encoder together with Haystack 1.x, starting from [`cahya/bert-base-indonesian-1.5G`](https://huggingface.co/cahya/bert-base-indonesian-1.5G).

**This is a reconstruction.** The scripts that trained the published models (the single pair in 2022, the multiset pair in 2023) were not kept. This one was rebuilt on 2026-12-06 from what the models and their Haystack evaluation logs show. Running it gives a model trained the same way as far as that is known. It is not guaranteed to reproduce the published weights or scores.

## Setup

Python 3.10. These versions were tested with a short run (32 samples, 8 steps, evaluation and saving included):

```bash
pip install "farm-haystack[inference,metrics]==1.26.4" "transformers==4.46.3" "torch==2.5.1" "numpy<2"
```

- Haystack 1.26.4 imports `transformers.modeling_utils.SequenceSummary`, which later `transformers` 4.x releases removed, so keep `transformers==4.46.3`.
- With torch ≥ 2.1, Haystack's DPR loss fails outside distributed training: it calls `torch.distributed.get_rank()` and only catches `RuntimeError`, but newer torch raises `ValueError`. The script patches this at import time, so no torch downgrade is needed.

## Data

Each file is a JSON list in the DPR / Haystack format:

```json
{"question": "...", "positive_ctxs": [{"title": "...", "text": "..."}], "hard_negative_ctxs": [{"title": "...", "text": "..."}]}
```

Haystack reads only these three fields. It takes the first positive and a random hard negative per question, and uses an empty passage when a question has no hard negative.

| Data | Where |
|---|---|
| SQuAD v2.0 (translated) | Not published. Convert a SQuAD-format file with Haystack's `haystack/utils/squad_to_dpr.py`. |
| NQ train | `train.json` in [`firqaaa/indo-biencoder-nq-train`](https://huggingface.co/datasets/firqaaa/indo-biencoder-nq-train) |
| NQ dev | `dev.json` in [`firqaaa/indo-biencoder-nq-dev`](https://huggingface.co/datasets/firqaaa/indo-biencoder-nq-dev) |

```python
from huggingface_hub import hf_hub_download

hf_hub_download("firqaaa/indo-biencoder-nq-train", "train.json", repo_type="dataset", local_dir="nq")
hf_hub_download("firqaaa/indo-biencoder-nq-dev", "dev.json", repo_type="dataset", local_dir="nq")
```

## Usage

```bash
# single pair: SQuAD only
python train_dpr.py --train squad-train-dpr.json --dev squad-dev-dpr.json --out runs/single

# multiset pair: SQuAD + NQ
python train_dpr.py --train squad-train-dpr.json nq/train.json --dev squad-dev-dpr.json nq/dev.json --out runs/multiset

# smoke test
python train_dpr.py --train nq/dev.json --dev nq/dev.json --out runs/smoke --epochs 1 --batch 4 --max-samples 32 --evaluate-every 4
```

When `--train` or `--dev` gets several files, they are joined in the order given and written to `OUT/data/`.

| Argument | Default | Meaning |
|---|---|---|
| `--train FILE...` | required | Training files |
| `--dev FILE...` | required | Dev files, evaluated every `--evaluate-every` batches |
| `--out DIR` | required | Output folder |
| `--base` | `cahya/bert-base-indonesian-1.5G` | Starting model for both encoders |
| `--epochs` | 3 | Haystack's default; the real value is unknown |
| `--batch` | 16 | Questions per batch |
| `--lr` | 1e-5 | Learning rate |
| `--evaluate-every` | 1000 | Batches between dev evaluations |
| `--max-samples` | all | Use a random sample of N questions, for quick tests |

## Settings: known and assumed

| Setting | Value | Basis |
|---|---|---|
| Base model | `cahya/bert-base-indonesian-1.5G` | `name_or_path` in the tokenizer config, and an identical vocabulary |
| Batch size | 16 | Haystack evaluates with the training batch size, and the dev supports in the logs fit batches of 16 questions × 2 passages exactly |
| Passages per question | 1 positive + 1 hard negative | Same supports |
| Max length, titles | 64 / 256 tokens, `embed_title=True` | Haystack defaults (assumed) |
| Learning rate, warmup, optimizer | 1e-5, 100 steps, AdamW | Haystack defaults (assumed) |
| Epochs | 3 | Unknown. The logs were written after 12,000 batches (single) and 27,288 (multiset), which doesn't settle it |

## Output

```
OUT/
├── data/                 train.json, dev.json (the joined input files)
├── query_encoder/        language_model.bin, language_model_config.json, tokenizer files
├── passage_encoder/      the same, for the context encoder
└── prediction_head_0.bin, prediction_head_0_config.json
```

Haystack saves `language_model.bin` with plain BERT weight names, and its config says `"model_type": "bert"`. `transformers`' `DPRQuestionEncoder` and `DPRContextEncoder` would load it with random encoder weights, so convert both folders first with [`../hub/make_safetensors.py`](../hub/):

```bash
python ../hub/make_safetensors.py runs/multiset/query_encoder question_encoder out/question
python ../hub/make_safetensors.py runs/multiset/passage_encoder ctx_encoder out/ctx
```

Then evaluate the converted pair with [`../evaluation/eval_inbatch.py`](../evaluation/):

```bash
python ../evaluation/eval_inbatch.py nq/dev.json --question out/question --ctx out/ctx
```

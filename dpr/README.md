# DPR for Indonesian

Indonesian [Dense Passage Retrieval](https://arxiv.org/abs/2004.04906) bi-encoders, trained with Haystack 1.x on machine-translated SQuAD v2.0 and Natural Questions (NQ). There are two pairs, each a question encoder and a context encoder:

| Pair | Question encoder | Context encoder | Trained on |
|---|---|---|---|
| single | [`firqaaa/indo-dpr-question_encoder-single-squad-base`](https://huggingface.co/firqaaa/indo-dpr-question_encoder-single-squad-base) | [`firqaaa/indo-dpr-ctx_encoder-single-squad-base`](https://huggingface.co/firqaaa/indo-dpr-ctx_encoder-single-squad-base) | SQuAD v2.0 (2022) |
| multiset | [`firqaaa/indo-dpr-question_encoder-multiset-base`](https://huggingface.co/firqaaa/indo-dpr-question_encoder-multiset-base) | [`firqaaa/indo-dpr-ctx_encoder-multiset-base`](https://huggingface.co/firqaaa/indo-dpr-ctx_encoder-multiset-base) | SQuAD v2.0 + NQ (2023) |

The training scripts that produced these models were not kept. [training/train_dpr.py](training/train_dpr.py) is a **reconstruction** (see below), and the other scripts were written on 2026-12-06 to fix and document the published models.

## Language and data

- **Language:** Indonesian (`id`)
- **SQuAD v2.0:** machine-translated by the author and converted to the DPR format. Not published. The dev set has 5,910 questions.
- **NQ:** the DPR release of Natural Questions, machine-translated: [`firqaaa/indo-biencoder-nq-train`](https://huggingface.co/datasets/firqaaa/indo-biencoder-nq-train) (58,764 questions) and [`firqaaa/indo-biencoder-nq-dev`](https://huggingface.co/datasets/firqaaa/indo-biencoder-nq-dev) (6,504). Both are CC BY-SA 3.0.

## Source

- **Paper:** Karpukhin et al. 2020, *Dense Passage Retrieval for Open-Domain Question Answering*
- **Reference models:** [`facebook/dpr-question_encoder-single-nq-base`](https://huggingface.co/facebook/dpr-question_encoder-single-nq-base) and the multiset pair, whose naming these models follow
- **Training code:** Haystack 1.x `DensePassageRetriever.train`
- **Base model:** [`cahya/bert-base-indonesian-1.5G`](https://huggingface.co/cahya/bert-base-indonesian-1.5G)

## Result

The paper reports retrieval top-k accuracy over all of Wikipedia. These models were only evaluated in batch, as Haystack does. Each dev question is compared with the 32 passages in its batch of 16 questions (one positive and one hard negative each), and *positive F1* is the share of questions whose own positive scores highest. The numbers are not comparable with the paper's.

| Pair | Dev set | Questions | Positive F1 | Average rank | Source |
|---|---|---:|---:|---:|---|
| single | SQuAD dev | 5,910 | 0.885 | | Haystack log, in the model card |
| multiset | SQuAD dev + NQ dev | 12,414 | 0.878 | 0.22 | Haystack log, in the model card |
| single | NQ dev | 6,504 | 0.514 | 1.52 | [eval_inbatch.py](evaluation/eval_inbatch.py), 2026-12-06 |
| multiset | NQ dev | 6,504 | 0.820 | 0.36 | [eval_inbatch.py](evaluation/eval_inbatch.py), 2026-12-06 |

The NQ-only rows were run on the Hub models with `transformers` 5.26. The single pair never saw NQ, so its 0.514 there measures how well it transfers, not a training result. The SQuAD rows can't be rerun, because the translated SQuAD data is not published.

## Layout

| Folder | Contents |
|---|---|
| [training/](training/) | `train_dpr.py`: Haystack 1.x training (reconstruction) |
| [evaluation/](evaluation/) | `eval_inbatch.py`: in-batch evaluation; `check_retrieval.py`: a 5-question sanity check |
| [hub/](hub/) | `make_safetensors.py`: weight-name fix; `make_dpr_cards.py`, `make_nq_cards.py`: model and dataset cards |

### training/

`train_dpr.py --train FILE... --dev FILE... --out DIR` trains both encoders from the base model. Several files per split are concatenated, for example SQuAD and NQ for the multiset pair.

What is known, and what is assumed:

| Setting | Value | Basis |
|---|---|---|
| Base model | `cahya/bert-base-indonesian-1.5G` | `name_or_path` in the tokenizer config, and an identical vocabulary |
| Batch size | 16 | Haystack evaluates with the training batch size, and the dev supports fit batches of 16 questions × 2 passages exactly |
| Passages per question | 1 positive + 1 hard negative | Same supports |
| Max length, titles | 64 / 256 tokens, `embed_title=True` | Haystack defaults (assumed) |
| Learning rate, warmup, optimizer | 1e-5, 100 steps, AdamW | Haystack defaults (assumed) |
| Epochs | 3 | Unknown. The logs were written after 12,000 batches (single) and 27,288 (multiset), which doesn't settle it |

Environment, tested with a short run on 2026-12-06 (32 samples, 8 steps, evaluation and saving included): Python 3.10, `farm-haystack[inference,metrics]==1.26.4`, `transformers==4.46.3`, `torch==2.5.1`, `numpy<2`. Haystack 1.26.4 fails with later `transformers` 4.x, which removed `SequenceSummary`. With torch ≥ 2.1 its DPR loss also breaks outside distributed training, and the script patches that.

Haystack saves `language_model.bin` with plain BERT weight names. Convert it before loading with `transformers`:

```bash
python hub/make_safetensors.py runs/multiset/query_encoder question_encoder out/question
python hub/make_safetensors.py runs/multiset/passage_encoder ctx_encoder out/ctx
```

### evaluation/

- `eval_inbatch.py DEV_JSON --pair {single,multiset}` reproduces Haystack's in-batch metrics for the Hub models. Haystack picks a random hard negative per question, and this script takes the first, so results can differ slightly from a Haystack run.
- `check_retrieval.py {single,multiset}` scores five questions against four passages (Borobudur, Danau Toba, Komodo, rendang). Every question should pick its own passage.

### hub/

- `make_safetensors.py SRC {question_encoder,ctx_encoder} OUT_DIR` renames the weights to the layout `DPRQuestionEncoder` and `DPRContextEncoder` expect. SRC is a Hub repo or a local Haystack output folder. On the Hub repos it reproduces the published `model.safetensors` exactly (same names, same tensors). It writes only to OUT_DIR.
- `make_dpr_cards.py {single,multiset} OUT_DIR` writes the two model cards of a pair. The multiset output matches the live cards. The single-pair cards on the Hub come from an earlier draft and differ in four lines of wording.
- `make_nq_cards.py OUT_DIR` writes the cards of the two NQ datasets, identical to the live ones.

## Known issues

- The published `pytorch_model.bin` files load with random encoder weights in `transformers`. `model.safetensors` was added to fix that, and `from_pretrained` picks it first.
- Both multiset encoders' `config.json` say `"model_type": "bert"` (the single pair's say `"dpr"`), so `transformers` prints a model-type warning. Loading still works.
- The SQuAD translation is not published, so the SQuAD results can't be reproduced from this folder.

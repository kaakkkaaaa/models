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
| [training/](training/) | `train_dpr.py`: Haystack 1.x training (reconstruction), with the known and assumed settings and a tested environment |
| [evaluation/](evaluation/) | `eval_inbatch.py`: in-batch evaluation of a published or local encoder pair; `check_retrieval.py`: a 5-question sanity check |
| [hub/](hub/) | `make_safetensors.py`: weight-name fix; `make_dpr_cards.py`, `make_nq_cards.py`: model and dataset cards |

Each folder has its own README with setup, usage and details. In short:

1. Train with `training/train_dpr.py`. Haystack saves the encoders with plain BERT weight names.
2. Convert both encoders with `hub/make_safetensors.py`, so `transformers` can load them.
3. Evaluate with `evaluation/eval_inbatch.py` on a dev file: a published pair with `--pair`, or your converted encoders with `--question` and `--ctx`. `evaluation/check_retrieval.py` sanity-checks the published pairs.

## Known issues

- The published `pytorch_model.bin` files load with random encoder weights in `transformers`. `model.safetensors` was added to fix that, and `from_pretrained` picks it first.
- Both multiset encoders' `config.json` say `"model_type": "bert"` (the single pair's say `"dpr"`), so `transformers` prints a model-type warning. Loading still works.
- The SQuAD translation is not published, so the SQuAD results can't be reproduced from this folder.

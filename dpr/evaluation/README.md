# evaluation/

Two scripts that test DPR encoder pairs. By default they load the published pairs from the Hugging Face Hub:

| Script | What it does |
|---|---|
| `eval_inbatch.py` | Haystack's in-batch metrics on a full dev file, for a published pair or any other pair, such as one you trained |
| `check_retrieval.py` | A quick check: 5 questions against 4 passages |

## Setup

```bash
pip install torch transformers huggingface_hub
```

Tested with `transformers` 5.26 and 4.57. Both scripts use CUDA or Apple MPS when available, and the CPU otherwise.

## eval_inbatch.py

```bash
python eval_inbatch.py DEV_JSON [--pair multiset|single] [--batch 16] [--limit N] [--max-query 64] [--max-passage 256]
python eval_inbatch.py DEV_JSON --question QUESTION_ENCODER --ctx CTX_ENCODER
```

| Argument | Default | Meaning |
|---|---|---|
| `--pair` | `multiset` | One of the published pairs |
| `--question`, `--ctx` | none | Any other pair: Hub repo ids or local folders. Give both. They replace `--pair` |
| `--batch` | 16 | Questions per batch, the same as the training batch size in Haystack |
| `--limit` | all | Only the first N questions |
| `--max-query`, `--max-passage` | 64, 256 | Truncation lengths in tokens |

To evaluate a model trained with [`../training/train_dpr.py`](../training/), convert both encoders first, then pass the converted folders:

```bash
python ../hub/make_safetensors.py runs/multiset/query_encoder question_encoder out/question
python ../hub/make_safetensors.py runs/multiset/passage_encoder ctx_encoder out/ctx
python eval_inbatch.py nq/dev.json --question out/question --ctx out/ctx
```

The script stops with an error, and does not evaluate random weights, in three cases:
- a folder is an unconverted Haystack output folder
- an encoder is missing weights, for example because the question and context encoders are swapped
- only one of `--question` and `--ctx` is given

The results JSON names the two encoders it used.

`DEV_JSON` is a dev file in the DPR / Haystack format, for example `dev.json` from [`firqaaa/indo-biencoder-nq-dev`](https://huggingface.co/datasets/firqaaa/indo-biencoder-nq-dev).

How it scores, following Haystack 1.x:

1. The file is read in order and cut into batches of 16 questions.
2. Each question brings its first positive and its first hard negative, or an empty passage if it has none, so a full batch has 32 candidate passages.
3. Every question is scored against every candidate in its batch by dot product. Questions are truncated to 64 tokens. Passages are encoded as title + text and truncated to 256 tokens.

The metrics have the names used in the model cards:

| Metric | Meaning |
|---|---|
| `positive_f1` | Share of questions whose own positive scores highest among the batch's candidates |
| `accuracy`, `f1_macro`, `f1_weighted` | Over all (question, candidate) pairs. The label is 1 for the question's own positive, and the prediction is 1 for its top candidate |
| `average_rank` | Mean 0-based rank of the question's own positive |
| `acc_and_f1` | (accuracy + positive F1) / 2 |

Haystack picks a random hard negative per question, while this script takes the first, so results can differ slightly from a Haystack run. The pair counts match Haystack's exactly.

Results on NQ dev (6,504 questions), run on 2026-12-06:

| Pair | Positive F1 | Accuracy | Average rank |
|---|---:|---:|---:|
| multiset | 0.8203 | 0.9888 | 0.3567 |
| single | 0.5137 | 0.9696 | 1.5211 |

The single pair was trained on SQuAD only, so its NQ score measures how well it transfers.

## check_retrieval.py

```bash
python check_retrieval.py [single|multiset]
```

The script encodes four short passages (Candi Borobudur, Danau Toba, Komodo, Rendang) and five questions. Every question should pick its own passage, and both Borobudur questions should pick Candi Borobudur. With random encoder weights, which is what the old `pytorch_model.bin` gives (see [`../hub/`](../hub/)), the picks look arbitrary, often the same passage for every question.

Expected output for the single pair:

```
'Di mana letak Candi Borobudur?' -> Candi Borobudur  scores=[63.4, 36.5, 32.8, 8.1]
'Pulau apa yang berada di tengah Danau Toba?' -> Danau Toba  scores=[16.3, 46.5, 19.5, 8.6]
'Apa kadal terbesar di dunia?' -> Komodo  scores=[9.0, 7.7, 48.6, -4.0]
'Dari daerah mana rendang berasal?' -> Rendang  scores=[5.1, 10.2, 8.2, 46.6]
'Kapan Candi Borobudur dibangun?' -> Candi Borobudur  scores=[57.1, 22.1, 18.4, 0.8]
```

The multiset pair also gets all five right, on a smaller scale (11.4 for the first question, against 5.6, 4.0 and 0.6). It prints a model-type warning, because its `config.json` says `"model_type": "bert"`. That warning is harmless.

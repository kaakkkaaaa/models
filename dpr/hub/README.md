# hub/

Scripts for the files published on the Hugging Face Hub. They write to a local folder and never upload anything.

| Script | Output |
|---|---|
| `make_safetensors.py` | `model.safetensors` with DPR weight names |
| `make_dpr_cards.py` | Model cards (`README.md`) for an encoder pair |
| `make_nq_cards.py` | Dataset cards for the two NQ datasets |

## make_safetensors.py

```bash
pip install torch safetensors huggingface_hub
python make_safetensors.py SRC {question_encoder,ctx_encoder} OUT_DIR
```

**The problem.** Haystack 1.x saves each encoder with plain BERT weight names (`encoder.layer.0...`). `transformers`' `DPRQuestionEncoder` and `DPRContextEncoder` expect `question_encoder.bert_model.<name>` and `ctx_encoder.bert_model.<name>`. Loaded as is, the encoder matches none of its weights and starts from random ones, with only a warning, so retrieval is no better than chance.

**The fix.** The script prefixes every weight name and drops the BERT pooler, which DPR does not use (it takes the `[CLS]` hidden state). It then writes `OUT_DIR/model.safetensors`, together with the config and tokenizer files, so `OUT_DIR` loads on its own.

`SRC` can be either of two things:

| SRC | Reads | Also writes |
|---|---|---|
| A Hub repo id, e.g. `firqaaa/indo-dpr-question_encoder-multiset-base` | `pytorch_model.bin` | The repo's config and tokenizer files |
| A local Haystack output folder, e.g. `runs/multiset/query_encoder` from [`../training/`](../training/) | `language_model.bin`, `language_model_config.json` | A DPR `config.json` and the tokenizer files |

Use `question_encoder` for the question / query encoder and `ctx_encoder` for the context / passage encoder.

```bash
python make_safetensors.py runs/multiset/query_encoder question_encoder out/question
python make_safetensors.py runs/multiset/passage_encoder ctx_encoder out/ctx
```

```python
from transformers import DPRQuestionEncoder
model = DPRQuestionEncoder.from_pretrained("out/question")
```

The `model.safetensors` files in the four `firqaaa/indo-dpr-*` repos were made with this script on 2026-12-06. Run on those repos, it gives the same names and tensors as the published files. On a Haystack output folder, the converted encoders load with no missing or unexpected weights.

## make_dpr_cards.py

```bash
python make_dpr_cards.py {single,multiset} OUT_DIR
```

Writes `OUT_DIR/question/README.md` and `OUT_DIR/ctx/README.md`. The scores, data description and dates are fixed in the script's `V` dictionary. Change them there when a card needs to change.

The multiset output is identical to the live cards. The single-pair cards on the Hub were written from an earlier draft of the script and differ in four lines of wording.

## make_nq_cards.py

```bash
python make_nq_cards.py OUT_DIR
```

Writes `OUT_DIR/train/README.md` and `OUT_DIR/dev/README.md` for [`firqaaa/indo-biencoder-nq-train`](https://huggingface.co/datasets/firqaaa/indo-biencoder-nq-train) and [`firqaaa/indo-biencoder-nq-dev`](https://huggingface.co/datasets/firqaaa/indo-biencoder-nq-dev). Its output is identical to the live cards. The statistics (question and passage counts, answer match rates, duplicates) were computed from the data files on 2026-12-06 and are fixed in the script's `V` dictionary.

Neither card script needs any packages beyond the Python standard library.

## Uploading

The scripts never upload. To publish a card by hand:

```bash
hf upload REPO_ID OUT_DIR/question/README.md README.md
hf upload REPO_ID OUT_DIR/train/README.md README.md --repo-type dataset
```

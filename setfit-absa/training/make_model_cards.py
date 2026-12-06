"""Finish the model cards SetFit writes for one training run (aspect + polarity model).

- points the model links and the inference example at the Hub repos instead of the local run folder;
- uses an Indonesian inference example;
- adds a section on how this Indonesian reproduction was trained and scored, and its limits.

Usage: python make_model_cards.py RUN_DIR   (RUN_DIR holds result.json and the two model folders)
"""

import json
import os
import re
import sys

run = sys.argv[1].rstrip("/")
r = json.load(open(os.path.join(run, "result.json")))
repo, domain, mode = r["repo"], r["domain"], r["mode"]
owner, name = repo.split("/")
dataset_id = f"firqaaa/setfit-absa-semeval-{domain}-id"
example = {"restaurants": "Makanannya enak, tetapi tempatnya terlalu ramai.",
           "laptops": "Baterainya awet, tetapi layarnya terlalu redup."}[domain]
unaligned = {"restaurants": "1.7%", "laptops": "0.3%"}[domain]
noun_runs = {"restaurants": "54%", "laptops": "51%"}[domain]
other_mode = f"{owner}/{name.removesuffix('-fewshot')}" if mode == "fewshot" else f"{repo}-fewshot"


def f(x):
    return f"{x:.4f}"


if mode == "fewshot":
    training = (f"Few-shot, as in the [SetFit ABSA guide](https://huggingface.co/docs/setfit/how_to/absa): "
                f"trained on the first 128 rows of the train split, with rows 128-255 as the development set "
                f"for early stopping. 5 epochs, evaluation every 50 steps.")
else:
    training = (f"Full data: the whole train split ({r['train_rows']:,} rows) except a development set of 10% of "
                f"the sentences ({r['dev_rows']:,} rows, seed 42) used for early stopping. With all oversampled "
                f"pairs a run would take days on a T4, so this run uses 1 epoch with `num_iterations=10` pairs per "
                f"sample, and each evaluation is capped at 50 steps.")

section = f"""## About this model

This is an Indonesian reproduction of the [SetFit ABSA guide](https://huggingface.co/docs/setfit/how_to/absa), trained on [`{dataset_id}`](https://huggingface.co/datasets/{dataset_id}), a machine translation of the SemEval-2014 Task 4 {domain} reviews. The two models work as a pair:

- aspect model: [`{repo}-aspect`](https://huggingface.co/{repo}-aspect)
- polarity model: [`{repo}-polarity`](https://huggingface.co/{repo}-polarity)

The {"full-data" if mode == "fewshot" else "few-shot"} version of the same pair is [`{other_mode}-aspect`](https://huggingface.co/{other_mode}-aspect) / [`-polarity`](https://huggingface.co/{other_mode}-polarity).

### Results

| split | rows | aspect accuracy | polarity accuracy |
|:--|--:|--:|--:|
| development ({"train rows 128-255" if mode == "fewshot" else "10% of train sentences"}) | {r['dev_rows']:,} | {f(r['dev']['aspect']['accuracy'])} | {f(r['dev']['polarity']['accuracy'])} |
| **test** | {r['test_rows']:,} | **{f(r['test']['aspect']['accuracy'])}** | **{f(r['test']['polarity']['accuracy'])}** |

The test split was never used for training or model selection. Its polarity labels are the official SemEval-2014 gold labels; its sentences and aspect spans are machine-translated like the rest of the data. The accuracies are the ones `AbsaTrainer.evaluate()` reports, and both start from the gold aspect spans:

- aspect accuracy: how well the aspect model separates the gold aspects from the other noun candidates spaCy proposes;
- polarity accuracy: the polarity of the gold aspects.

Neither is an end-to-end score. At inference time the model can only find aspects that spaCy proposes as candidates (runs of `NOUN`/`PROPN` tokens), and only about {noun_runs} of the gold test aspects consist of such tokens alone.

### Training

{training}

The other settings follow the English reference model [`tomaarsen/setfit-absa-bge-small-en-v1.5-restaurants-aspect`](https://huggingface.co/tomaarsen/setfit-absa-bge-small-en-v1.5-restaurants-aspect): body learning rate (2e-5, 1e-5), head learning rate 0.01, oversampling, `CosineSimilarityLoss`, warmup 0.1, seed 42, early stopping with patience 5 and the best checkpoint kept. The batch size is {r['batch']} instead of 256, because 256 does not fit on a 16 GB T4 with this base model{" (and 128 does not fit for the full data)" if mode == "full" else ""}. The training script is [`train_absa.py`](https://huggingface.co/datasets/{dataset_id}/blob/main/scripts/train_absa.py).

### spaCy model

Aspect candidates come from [`id_core_web_lg`](https://huggingface.co/firqaaa/id_core_web_lg) 0.1.0, which needs spaCy >=3.8.18,<3.9:

```bash
pip install setfit "spacy>=3.8.18,<3.9"
pip install https://huggingface.co/firqaaa/id_core_web_lg/resolve/main/id_core_web_lg-0.1.0-py3-none-any.whl
```

`id_core_web_lg` is licensed CC BY-NC-SA 4.0 for research use only, so these models carry the same license.

### Limitations

- The training data is machine-translated and was not checked by hand. See the [dataset card](https://huggingface.co/datasets/{dataset_id}) for how it was made.
- A gold span must line up with spaCy tokens, otherwise SetFit skips it in training and evaluation. This affects {unaligned} of the test spans, mostly where the translation joins words with a dash without spaces (`enak—sushinya`).
- The tokenizer splits the clitic *-nya* off (`baterai` + `nya`), so predicted aspects usually leave it out, while many gold spans include it (`baterainya`).

"""

for kind in ["aspect", "polarity"]:
    p = os.path.join(run, f"{name}-{kind}", "README.md")
    s = open(p).read()
    local = f"runs/{domain}-{mode}/{name}"  # the path the model was saved to on the training VM
    s = s.replace(f"https://huggingface.co/{local}", f"https://huggingface.co/{repo}")
    s = s.replace(f'"{local}-', f'"{repo}-').replace(f"[{local}-", f"[{repo}-")
    assert "runs/" not in s, f"local path left in {p}"
    s = s.replace('preds = model("The food was great, but the venue is just way too busy.")',
                  f'preds = model("{example}")')
    s = s.replace("model = AbsaModel.from_pretrained(\n", "model = AbsaModel.from_pretrained(\n    # needs id_core_web_lg, see \"spaCy model\" above\n", 1)
    s = re.sub(r"\n## About this model\n.*?(?=\n## Model Details)", "\n", s, flags=re.S)  # idempotent
    s = s.replace("\n## Model Details", "\n" + section + "## Model Details", 1)
    open(p, "w").write(s)
    print("wrote", p)

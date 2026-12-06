"""Write README.md dataset cards for the two translated datasets from their final files."""

import json
import os
import sys

import pandas as pd

ROOT = sys.argv[1]  # folder holding out-restaurants/ and out-laptops/
EXAMPLES = {
    "restaurants": ["Best of all is the warm vibe, the owner is super friendly and service is fast.",
                    "The price is reasonable although the service is poor."],
    "laptops": ["I charge it at night and skip taking the cord with me because of the good battery life.",
                "However, the multi-touch gestures and large tracking area make having an external mouse unnecessary (unless you're gaming)."],
}
CITATION = """@inproceedings{pontiki-etal-2014-semeval,
    title = "{S}em{E}val-2014 Task 4: Aspect Based Sentiment Analysis",
    author = "Pontiki, Maria  and
      Galanis, Dimitris  and
      Pavlopoulos, John  and
      Papageorgiou, Harris  and
      Androutsopoulos, Ion  and
      Manandhar, Suresh",
    editor = "Nakov, Preslav  and
      Zesch, Torsten",
    booktitle = "Proceedings of the 8th International Workshop on Semantic Evaluation ({S}em{E}val 2014)",
    month = aug,
    year = "2014",
    address = "Dublin, Ireland",
    publisher = "Association for Computational Linguistics",
    url = "https://aclanthology.org/S14-2004",
    doi = "10.3115/v1/S14-2004",
    pages = "27--35",
}"""

for name in ["restaurants", "laptops"]:
    out = os.path.join(ROOT, f"fixed-{name}")
    xml_name = {"restaurants": "Restaurants", "laptops": "Laptops"}[name]
    src_id = f"tomaarsen/setfit-absa-semeval-{name}"
    repo_id = f"firqaaa/setfit-absa-semeval-{name}-id"
    splits = {s: pd.read_parquet(os.path.join(out, "data", f"{s}-00000-of-00001.parquet")) for s in ["train", "test"]}
    src_rows = {"restaurants": {"train": 3693, "test": 1134}, "laptops": {"train": 2358, "test": 654}}[name]
    review = [json.loads(l) for l in open(os.path.join(out, "review.jsonl"))]
    dropped = sum(1 for r in review if not r["reason"].startswith("span occurs"))
    guessed = sum(1 for r in review if r["reason"].startswith("span occurs"))
    by_model = sum(1 for r in review if "occurrence check" in r["reason"])
    total_src = sum(src_rows.values())
    total = sum(len(d) for d in splits.values())

    ex_lines = []
    for en in EXAMPLES[name]:
        g = splits["train"][splits["train"].text_en.str.strip() == en]
        for _, r in g.iterrows():
            ex_lines.append(json.dumps({"text": r.text, "span": r.span, "label": r.label, "ordinal": int(r.ordinal),
                                        "text_en": r.text_en, "span_en": r.span_en, "ordinal_en": int(r.ordinal_en)},
                                       ensure_ascii=False))
    split_table = "\n".join(
        f"| {s} | {src_rows[s]:,} | {len(d):,} |" for s, d in splits.items())

    yaml_splits = "\n".join(
        f"  - name: {s}\n    num_examples: {len(d)}" for s, d in splits.items())
    card = f"""---
language:
- id
license: unknown
task_categories:
- text-classification
tags:
- absa
- aspect-based-sentiment-analysis
- setfit
- machine-translated
- semeval-2014
source_datasets:
- {src_id}
pretty_name: SemEval-2014 ABSA {name.capitalize()} (Indonesian, machine-translated)
dataset_info:
  features:
  - name: text
    dtype: string
  - name: span
    dtype: string
  - name: label
    dtype: string
  - name: ordinal
    dtype: int64
  - name: text_en
    dtype: string
  - name: span_en
    dtype: string
  - name: ordinal_en
    dtype: int64
  splits:
{yaml_splits}
configs:
- config_name: default
  data_files:
  - split: train
    path: data/train-*
  - split: test
    path: data/test-*
---

# SemEval-2014 ABSA {name.capitalize()}: Indonesian translation

This is an Indonesian, machine-translated version of [`{src_id}`](https://huggingface.co/datasets/{src_id}), the {name} reviews from SemEval-2014 Task 4 in the format [SetFit ABSA](https://github.com/huggingface/setfit) expects. The columns `text`, `span`, `label` and `ordinal` work the same way as in the source, so the dataset can be used with `AbsaTrainer` as it is. Every row also keeps the English sentence and span, so you can check the alignment.

The translation was made with a language model (`gemma3:12b-it-qat` through Ollama) and nobody has reviewed it by hand. Treat it as silver data: good for training and experiments, but a hand-checked test set gives more reliable evaluation numbers.

## Example

```json
{chr(10).join(ex_lines)}
```

## Fields

- `text`: the review sentence in Indonesian.
- `span`: the aspect term, copied exactly from `text`.
- `label`: the polarity of the aspect (`positive`, `negative`, `neutral`, `conflict`), copied from the source for the train split. The source's test split ships without labels, so the **test labels come from the official SemEval-2014 gold test file** (`ABSA_Gold_TestData/{xml_name}_Test_Gold.xml`, via [`alexcadillon/SemEval2014Task4`](https://huggingface.co/datasets/alexcadillon/SemEval2014Task4)). Each row was matched on its English sentence, span and occurrence, and every row matched exactly one gold aspect (`scripts/add_test_labels.py`).
- `ordinal`: which occurrence of `span` in `text` is meant (0 = the first), counted in the Indonesian text.
- `text_en`, `span_en`, `ordinal_en`: the original English row.

## Splits

| split | source rows | rows here |
|---|---:|---:|
{split_table}

{total:,} of {total_src:,} rows ({100 * total / total_src:.1f}%) are kept. The {dropped} rows that are missing are listed with the reason in [`review.jsonl`](review.jsonl).

## How it was made

The aspect spans are aligned in context: an aspect is not translated on its own but taken from the translated sentence, in the form the sentence uses it (for example *battery life* → `daya tahan baterainya`, *staff* → `stafnya`).

1. Each distinct English sentence is translated into Indonesian once (temperature 0). All rows of a sentence share that translation.
2. For each aspect, the model is given the English sentence, the English aspect and the Indonesian sentence, and asked to copy the Indonesian words that translate exactly that aspect: without opinion words, `yang` clauses or demonstratives that are not in the English aspect. The answer is kept only if it is an exact substring of the Indonesian sentence.
3. A rule trims a trailing `yang` clause when the part before it is already as long as the English aspect (`suasana yang hangat` → `suasana` for *atmosphere*). Spans that still contained `yang` were sent to a stricter second prompt and checked by hand; most of them are right, because the English aspect also has a modifier (*upgraded memory* → `memori yang ditingkatkan`).
4. `ordinal` is recounted in the Indonesian text. When the Indonesian span occurs more than once ({guessed:,} rows), two rules decide which occurrence is meant:
   - if the English aspect occurs as many times in the English sentence as the span does in the Indonesian one, the mentions line up one to one and the English ordinal is used;
   - otherwise the model is shown the English sentence with the aspect marked and the Indonesian sentence with every occurrence numbered, and picks one ({by_model:,} rows). This fixes cases like *extended warranties* (once in English, after *an extended warranty*) vs. `garansi perpanjangan` (twice in Indonesian, because Indonesian leaves the plural unmarked), but it is wrong for roughly a third of these rows.

   All these rows are kept and listed in `review.jsonl` with the rule that set their ordinal.
5. Rows where no exact Indonesian span could be found went through a recovery pass, which matches the model's answer while ignoring case, spaces, quotes and asterisks. Every recovered row was checked by hand. Rows that still have no span, usually because the translation dropped or rephrased the aspect, are left out and listed in `review.jsonl`.

The translations themselves were never edited to make alignment easier. For example, plurals stay unmarked where natural Indonesian leaves them unmarked.

The scripts are in [`scripts/`](scripts): `translate_absa.py` (steps 1, 2 and the first alignment), `refine_yang.py` (step 3), `fix_passes.py` (the recovery pass and the occurrence check), `finalise_fixes.py` (the ordinal rules and the hand-checked decisions), `add_test_labels.py` (the gold test labels) and `make_cards.py` (this card).

## Limitations

- Machine translation: some word choices are loose (for example *scallops* → `kerang`, the general word for shellfish), and sometimes the translation changes the aspect (*staff* → `pelayanannya`, "the service").
- Some spans still include or leave out a word compared with the English aspect.
- Product, dish and software names, and loanwords that Indonesian reviewers use as they are (`menu`, `sushi`, `keyboard`, `Windows 7`), stay in English.
- The labels were not checked again after translation. In a few rows the translation may soften or sharpen the sentiment.

## Source and license

The source sentences and labels come from SemEval-2014 Task 4 through [`{src_id}`](https://huggingface.co/datasets/{src_id}), which gives no license. This translation follows the terms of the original data. Please cite the SemEval task:

```bibtex
{CITATION}
```
"""
    with open(os.path.join(out, "README.md"), "w") as fh:
        fh.write(card)
    print(repo_id, total, "/", total_src, "dropped", dropped, "guessed", guessed)

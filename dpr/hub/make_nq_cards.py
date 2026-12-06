"""Write dataset cards for firqaaa/indo-biencoder-nq-{train,dev}.  Usage: make_nq_cards.py OUT_DIR"""
import json, os, sys

TRAIN, DEV = "firqaaa/indo-biencoder-nq-train", "firqaaa/indo-biencoder-nq-dev"
MQ, MC = "firqaaa/indo-dpr-question_encoder-multiset-base", "firqaaa/indo-dpr-ctx_encoder-multiset-base"

V = {
    "train": dict(
        repo=TRAIN, other=DEV, other_name="dev", file="train.json", split="train", n="58,764", orig="58,880",
        size="10K<n<100K", pos="495,496", hn="117,347", no_hn="65", hn_dist="two for 58,644 questions, one for 53, three for 2",
        dup="1,273", empty="35", ans_first="63.6%", ans_any="74.4%", nogold="70",
        overlap=f"266 questions in [`{DEV}`](https://huggingface.co/datasets/{DEV}) have the same text as a question here once translated.",
    ),
    "dev": dict(
        repo=DEV, other=TRAIN, other_name="train", file="dev.json", split="validation", n="6,504", orig="6,515",
        size="1K<n<10K", pos="54,841", hn="12,995", no_hn="6", hn_dist="two for 6,497 questions, one for 1",
        dup="18", empty="10", ans_first="66.7%", ans_any="79.1%", nogold="1",
        overlap=f"266 questions here have the same text as a question in [`{TRAIN}`](https://huggingface.co/datasets/{TRAIN}) once translated, so this split is not fully disjoint from it.",
    ),
}

EXAMPLE = {
    "dev": {
        "question": "Siapa yang menyanyi apakah dia mencintaiku dengan reba",
        "answer": ["Linda Davis"],
        "positive_ctxs": [{"title": "Apakah Dia Mencintaimu",
                           "text": "Does He Love You adalah lagu yang ditulis oleh Sandy Knox dan Billy Stritch, dan direkam sebagai duet oleh seniman musik country Amerika Reba McEntire dan Linda Davis. …",
                           "score": 1000, "passage_id": "11828866"}, "… 4 more"],
        "hard_negative_ctxs": [{"title": "Mengapa Kau Tidak Mencintaiku (lagu Beyoncé)",
                                "text": "Menurut lirik lagu \"Why Dont You Love Me\", Knowles mengincar seorang wanita yang mempertanyakan minat cintanya …",
                                "score": 14, "passage_id": "14525568"}, "… 1 more"],
    },
    "train": {
        "question": "Big Little Lies musim 2 berapa banyak episode",
        "answer": ["tujuh"],
        "positive_ctxs": [{"title": "Big Little Lies (serial TV)",
                           "text": "Film ini mendapat 16 nominasi Emmy Award dan memenangkan delapan, termasuk Outstanding Limited Series dan penghargaan akting untuk Kidman, Skarsgård, dan Dern. …",
                           "score": 1000, "passage_id": "18768923"}, "… 8 more"],
        "hard_negative_ctxs": [{"title": "Orang-orang kecil, Dunia Besar",
                                "text": "menit dari musim kedua-A akhir, \"Farm Overload\". Kerumunan telah berkumpul di sekitar Jacob, …",
                                "score": 13, "passage_id": "7459116"}, "… 1 more"],
    },
}


def card(k):
    v = V[k]
    ex = json.dumps(EXAMPLE[k], ensure_ascii=False, indent=2)
    return f"""---
license: cc-by-sa-3.0
language:
- id
pretty_name: Indonesian Natural Questions for DPR ({k})
size_categories:
- {v['size']}
task_categories:
- text-retrieval
- question-answering
task_ids:
- document-retrieval
tags:
- dpr
- dense-retrieval
- natural-questions
- machine-translated
---

# Indonesian Natural Questions for DPR ({k} split)

An Indonesian machine translation of the Natural Questions (NQ) **{k}** file that the
[DPR](https://github.com/facebookresearch/DPR) authors released for training bi-encoder retrievers. Each row is a question with its
answer, passages that answer it, and hard-negative passages that do not.

This repo holds the {k} split. The {v['other_name']} split is [`{v['other']}`](https://huggingface.co/datasets/{v['other']}).

| Split | Repo | File | Questions |
| --- | --- | --- | ---: |
| train | [`{TRAIN}`](https://huggingface.co/datasets/{TRAIN}) | `train.json` | 58,764 |
| dev | [`{DEV}`](https://huggingface.co/datasets/{DEV}) | `dev.json` | 6,504 |

The NQ part of the Indonesian multiset DPR models was trained and evaluated on these two splits:
[`{MQ}`](https://huggingface.co/{MQ}) and [`{MC}`](https://huggingface.co/{MC}).

## Contents of this split

| | |
| --- | ---: |
| Questions | {v['n']} (the original DPR file has {v['orig']}) |
| Positive passages | {v['pos']} (median 4 per question, at most 101) |
| Hard-negative passages | {v['hn']} ({v['hn_dist']}; none for {v['no_hn']}) |
| Question length | median 7 words |
| Length of the first positive passage | median about 74 words |

## Format

`{v['file']}` is one JSON array. Each element looks like this (texts shortened):

```json
{ex}
```

| Field | Content |
| --- | --- |
| `question` | The NQ question, translated. NQ questions are real Google search queries, so many are lower-case and ungrammatical, and the translations keep that style. |
| `answer` | A list holding one short answer, translated. |
| `positive_ctxs` | Wikipedia passages that answer the question. The first one, with `score` 1000, is the passage matched to the NQ annotation; the others come from the original DPR file. |
| `hard_negative_ctxs` | Passages that look relevant but do not contain the answer, taken from the original DPR file. |
| `title`, `text` | The Wikipedia article title and the passage text, both translated. In the English original each passage is a 100-word chunk of the article. |
| `score`, `passage_id` | Copied unchanged from the original file. |

### Differences from the original DPR file

- The original field `answers` (a list of all accepted answers) is named `answer` here and keeps one answer.
- At most two hard negatives are kept per question (three for two questions), and `negative_ctxs` (random negatives) is left out.
- There are {v['n']} questions instead of {v['orig']}. Which questions were dropped, and why, is not recorded.

## Usage

With 🤗 Datasets (the split is named `{v['split']}`):

```python
from datasets import load_dataset

ds = load_dataset("{v['repo']}", split="{v['split']}")
row = ds[0]
print(row["question"], "->", row["answer"][0])
print(row["positive_ctxs"][0]["title"])
```

The file is already in the format Haystack 1.x reads in `DensePassageRetriever.train`. Download both splits into one folder and pass their file names:

```python
from huggingface_hub import hf_hub_download

hf_hub_download("{TRAIN}", "train.json", repo_type="dataset", local_dir="data/nq-id")
hf_hub_download("{DEV}", "dev.json", repo_type="dataset", local_dir="data/nq-id")

# retriever = DensePassageRetriever(...)
# retriever.train(data_dir="data/nq-id", train_filename="train.json", dev_filename="dev.json", ...)
```

## Limitations

- **Machine translation.** Questions, answers, titles and passages were translated separately, so they do not always match:
  the answer string appears in the first positive passage for {v['ans_first']} of the questions, and in some positive
  passage for {v['ans_any']}. Some titles and phrases are left in English (for example song and film titles).
  Do not use `answer` for exact-match reader evaluation without checking it.
- **Duplicates.** {v['dup']} questions repeat the text of another question in this split, mostly because different English
  questions became the same Indonesian sentence. {v['overlap']}
- **Small gaps.** {v['empty']} passages have empty text, and {v['nogold']} questions have no positive with `score` 1000.
- **Content.** NQ asks about English Wikipedia, so most questions are about American and European topics, not Indonesian ones.

## Source and licence

The source is the DPR release of Natural Questions (`biencoder-nq-{k}.json`). Natural Questions is released by Google under
CC BY-SA 3.0, and the passages come from English Wikipedia, which is also CC BY-SA. This translation is a derivative of
that data and is released under the same licence, CC BY-SA 3.0.

## Citation

```bibtex
@inproceedings{{karpukhin-etal-2020-dense,
    title = "Dense Passage Retrieval for Open-Domain Question Answering",
    author = "Karpukhin, Vladimir and Oguz, Barlas and Min, Sewon and Lewis, Patrick and Wu, Ledell and Edunov, Sergey and Chen, Danqi and Yih, Wen-tau",
    booktitle = "Proceedings of the 2020 Conference on Empirical Methods in Natural Language Processing (EMNLP)",
    year = "2020",
    pages = "6769--6781",
    url = "https://aclanthology.org/2020.emnlp-main.550",
}}

@article{{kwiatkowski-etal-2019-natural,
    title = "Natural Questions: A Benchmark for Question Answering Research",
    author = "Kwiatkowski, Tom and Palomaki, Jennimaria and Redfield, Olivia and Collins, Michael and Parikh, Ankur and Alberti, Chris and Epstein, Danielle and Polosukhin, Illia and Devlin, Jacob and Lee, Kenton and Toutanova, Kristina and Jones, Llion and Kelcey, Matthew and Chang, Ming-Wei and Dai, Andrew M. and Uszkoreit, Jakob and Le, Quoc and Petrov, Slav",
    journal = "Transactions of the Association for Computational Linguistics",
    volume = "7",
    year = "2019",
    pages = "452--466",
    url = "https://aclanthology.org/Q19-1026",
}}
```
"""


out = sys.argv[1]
for k in V:
    os.makedirs(os.path.join(out, k), exist_ok=True)
    with open(os.path.join(out, k, "README.md"), "w") as f:
        f.write(card(k))
    print("wrote", os.path.join(out, k, "README.md"))

"""Write README.md model cards for the Indonesian DPR encoder pairs (single-squad and multiset).

Usage: python make_dpr_cards.py {single,multiset} OUT_DIR
       (writes OUT_DIR/question/README.md and OUT_DIR/ctx/README.md)
"""

import os
import sys

variant, out = sys.argv[1], sys.argv[2]
NAMES = {"single": "single-squad-base", "multiset": "multiset-base"}
OTHER = "multiset" if variant == "single" else "single"
Q = f"firqaaa/indo-dpr-question_encoder-{NAMES[variant]}"
C = f"firqaaa/indo-dpr-ctx_encoder-{NAMES[variant]}"
OQ = f"firqaaa/indo-dpr-question_encoder-{NAMES[OTHER]}"
OC = f"firqaaa/indo-dpr-ctx_encoder-{NAMES[OTHER]}"
NQ_TRAIN, NQ_DEV = "firqaaa/indo-biencoder-nq-train", "firqaaa/indo-biencoder-nq-dev"

SQUAD_DATA = ("SQuAD v2.0 was machine-translated into Indonesian by the author and converted to the DPR format: each "
              "question comes with its positive passage (the passage that contains the answer) and hard-negative passages "
              "(passages that look relevant but do not contain the answer). The translated SQuAD data is not published.")

V = {
    "single": dict(
        data_title="SQuAD v2.0",
        data_phrase="a machine translation of SQuAD v2.0",
        datasets_yaml="- rajpurkar/squad_v2",
        naming=(f'"single" means the pair was trained on one dataset, following the naming of '
                f'[`facebook/dpr-question_encoder-single-nq-base`](https://huggingface.co/facebook/dpr-question_encoder-single-nq-base). '
                f'The **multiset** pair, [`{OQ}`](https://huggingface.co/{OQ}) and [`{OC}`](https://huggingface.co/{OC}), '
                f'was trained on SQuAD v2.0 and Natural Questions together.'),
        training_data=(SQUAD_DATA + "\n\nThe development set has 5,910 questions. That is close to the 5,928 answerable "
                       "questions in the official SQuAD v2.0 dev set, so it is likely the answerable dev questions minus a "
                       "few that were lost in translation or conversion."),
        batches="12,000",
        pos=("0.8849", "5,910"), neg=("0.9963", "183,090"),
        extra=[("Accuracy", "0.9928"), ("Macro average F1", "0.9406"), ("Weighted average F1", "0.9928")],
        extra_note="",
        n_q="5,910", pos_f1="0.885", pct="88.5%",
        scores="63.4 (Borobudur), 36.5, 32.8 and 8.1",
        compare="",
        saved="2022",
    ),
    "multiset": dict(
        data_title="SQuAD v2.0 + Natural Questions",
        data_phrase="machine translations of SQuAD v2.0 and Natural Questions",
        datasets_yaml=f"- rajpurkar/squad_v2\n- google-research-datasets/natural_questions\n- {NQ_TRAIN}\n- {NQ_DEV}",
        naming=(f'"multiset" means the pair was trained on several datasets together, following the naming of '
                f'[`facebook/dpr-question_encoder-multiset-base`](https://huggingface.co/facebook/dpr-question_encoder-multiset-base) '
                f'(which used other English datasets). The **single** pair, [`{OQ}`](https://huggingface.co/{OQ}) and '
                f'[`{OC}`](https://huggingface.co/{OC}), was trained on SQuAD v2.0 alone.'),
        training_data=(
            "Two datasets in the DPR format, where each question comes with its positive passage (the passage that "
            "contains the answer) and hard-negative passages (passages that look relevant but do not contain the answer):\n\n"
            "- **SQuAD v2.0**, machine-translated into Indonesian by the author. The translated SQuAD data is not published.\n"
            f"- **Natural Questions**: [`{NQ_TRAIN}`](https://huggingface.co/datasets/{NQ_TRAIN}) (58,764 questions) and "
            f"[`{NQ_DEV}`](https://huggingface.co/datasets/{NQ_DEV}) (6,504 questions), Indonesian machine translations of "
            "the NQ training and dev files released with DPR (58,880 and 6,515 questions in the original), including "
            "their hard negatives. Passages are 100-word chunks of Wikipedia articles, each with its article title.\n\n"
            "The development set has 12,414 questions: the 5,910 questions of the translated SQuAD v2.0 dev set "
            f"(the dev set of the single pair) plus the 6,504 of `{NQ_DEV}`."),
        batches="27,288",
        pos=("0.8783", "12,414"), neg=("0.9961", "384,778"),
        extra=[("Loss", "0.0220"), ("Accuracy", "0.9924"), ("Macro average F1", "0.9372"),
               ("Weighted average F1", "0.9924"), ("Accuracy and F1", "0.9353"), ("Average rank", "0.2194")],
        extra_note=(" *Average rank* is the mean rank of the right passage among the 32 candidates, counting from 0, "
                    "so 0.22 means the right passage is usually first. *Accuracy and F1* is the mean of the accuracy and "
                    "the positive F1."),
        n_q="12,414", pos_f1="0.878", pct="87.8%",
        scores="11.4 (Borobudur), 5.6, 4.0 and 0.6",
        compare=(f"\n\nThe single pair scores 0.885 on the SQuAD dev questions alone. The two numbers come from "
                 f"different dev sets, so they do not show which pair is better."),
        saved="2023",
    ),
}[variant]

USAGE = f'''```python
import torch
from transformers import (DPRContextEncoder, DPRContextEncoderTokenizer,
                          DPRQuestionEncoder, DPRQuestionEncoderTokenizer)

q_tok = DPRQuestionEncoderTokenizer.from_pretrained("{Q}")
q_enc = DPRQuestionEncoder.from_pretrained("{Q}").eval()
c_tok = DPRContextEncoderTokenizer.from_pretrained("{C}")
c_enc = DPRContextEncoder.from_pretrained("{C}").eval()

passages = [
    ("Candi Borobudur", "Candi Borobudur adalah candi Buddha terbesar di dunia yang terletak di Magelang, Jawa Tengah. "
                        "Candi ini dibangun pada abad ke-9 pada masa Dinasti Syailendra."),
    ("Danau Toba", "Danau Toba adalah danau vulkanik terbesar di Indonesia yang terletak di Sumatera Utara. "
                   "Di tengah danau terdapat Pulau Samosir."),
    ("Komodo", "Komodo adalah spesies kadal terbesar di dunia yang hidup di Pulau Komodo, Rinca, dan Flores "
               "di Nusa Tenggara Timur."),
    ("Rendang", "Rendang adalah masakan daging berbumbu yang dimasak lama dengan santan, berasal dari "
                "Minangkabau, Sumatera Barat."),
]
questions = ["Di mana letak Candi Borobudur?", "Pulau apa yang berada di tengah Danau Toba?",
             "Apa kadal terbesar di dunia?", "Dari daerah mana rendang berasal?"]

with torch.no_grad():
    # passages are encoded as (title, text) pairs
    p = c_tok([t for t, _ in passages], [x for _, x in passages],
              padding=True, truncation=True, max_length=256, return_tensors="pt")
    p_emb = c_enc(**p).pooler_output                      # (4, 768)
    q = q_tok(questions, padding=True, truncation=True, max_length=64, return_tensors="pt")
    q_emb = q_enc(**q).pooler_output                      # (4, 768)

scores = q_emb @ p_emb.T                                  # dot product, higher = more relevant
for question, s in zip(questions, scores):
    print(question, "->", passages[int(s.argmax())][0])
```

Output:

```
Di mana letak Candi Borobudur? -> Candi Borobudur
Pulau apa yang berada di tengah Danau Toba? -> Danau Toba
Apa kadal terbesar di dunia? -> Komodo
Dari daerah mana rendang berasal? -> Rendang
```

The scores for the first question are {V["scores"]}: the right passage wins by a clear margin. This was checked with transformers 4.57 and 5.26.'''

HAYSTACK = f'''With [Haystack 1.x](https://github.com/deepset-ai/haystack/tree/v1.x) (`farm-haystack`), which was used to train the pair, pass the question encoder and the context encoder:

```python
from haystack.document_stores import InMemoryDocumentStore
from haystack.nodes import DensePassageRetriever

retriever = DensePassageRetriever(
    document_store=InMemoryDocumentStore(similarity="dot_product"),
    query_embedding_model="{Q}",
    passage_embedding_model="{C}",
    max_seq_len_query=64,
    max_seq_len_passage=256,
    embed_title=True,
)
```'''

extra_rows = "\n".join(f"| {k} | {v} |" for k, v in V["extra"])

for kind, repo, cls in [("question", Q, "DPRQuestionEncoder"), ("ctx", C, "DPRContextEncoder")]:
    is_q = kind == "question"
    role = "question encoder" if is_q else "context (passage) encoder"
    does = ("It turns a question into a 768-dimensional vector. Passages are encoded with the matching context encoder, "
            "and the passages whose vectors have the highest dot product with the question vector are the most relevant."
            if is_q else
            "It turns a passage (title and text) into a 768-dimensional vector, so a collection of passages can be encoded "
            "once and stored in an index. Questions are encoded with the matching question encoder, and the passages whose "
            "vectors have the highest dot product with the question vector are the most relevant.")
    card = f"""---
language:
- id
license: apache-2.0
library_name: transformers
pipeline_tag: feature-extraction
tags:
- dpr
- dense-passage-retrieval
- retrieval
- question-answering
- feature-extraction
base_model: cahya/bert-base-indonesian-1.5G
datasets:
{V["datasets_yaml"]}
metrics:
- accuracy
- f1
---

# Indonesian DPR {role} ({V["data_title"]})

This is the **{role}** of an Indonesian [Dense Passage Retrieval](https://arxiv.org/abs/2004.04906) (DPR) model, trained on {V["data_phrase"]}. {does}

Use it together with its pair:

| Role | Model |
|---|---|
| question encoder | [`{Q}`](https://huggingface.co/{Q}){" (this model)" if is_q else ""} |
| context encoder | [`{C}`](https://huggingface.co/{C}){"" if is_q else " (this model)"} |

Typical uses are the retrieval step of open-domain question answering (find the passages that may contain the answer, then pass them to a reader model) and semantic search over Indonesian text.

{V["naming"]}

## Model details

| | |
|---|---|
| Architecture | `{cls}`: BERT-base, 12 layers, hidden size 768, 12 attention heads |
| Base model | [`cahya/bert-base-indonesian-1.5G`](https://huggingface.co/cahya/bert-base-indonesian-1.5G) (uncased, 32,000-token WordPiece vocabulary) |
| Output | the `[CLS]` hidden state (`pooler_output`), 768 dimensions, no projection layer |
| Similarity | dot product |
| Sequence length | 64 tokens for questions and 256 for passages are the lengths the usage examples use |
| Training framework | Haystack 1.x DPR training |

## Training data

{V["training_data"]}

## Evaluation

Haystack reported these numbers on the development set after {V["batches"]} training batches. Both encoders were trained together in one run, so the two model cards show the same table.

| Class | Precision | Recall | F1 | Support |
|---|---:|---:|---:|---:|
| positive | {V["pos"][0]} | {V["pos"][0]} | {V["pos"][0]} | {V["pos"][1]} |
| hard_negative | {V["neg"][0]} | {V["neg"][0]} | {V["neg"][0]} | {V["neg"][1]} |

| Metric | Value |
|---|---:|
{extra_rows}

**What these numbers measure.** The evaluation runs in batches of 16 questions, each with 1 positive and 1 hard-negative passage, so each question is compared with 32 passages: its own positive and hard negative, and the passages of the other 15 questions. The question's top-scoring passage is its prediction. The positive F1 of **{V["pos_f1"]}** therefore means that for {V["pct"]} of the dev questions, the right passage scored highest among the 32 candidates. (The support counts confirm this layout: {V["n_q"]} questions in batches of 16 give exactly {V["neg"][1]} negative pairs.){V["extra_note"]}{V["compare"]}

This is an in-batch score. It is not the top-k retrieval accuracy over a full passage collection that the DPR paper reports, and it is not comparable with those numbers. The model has not been evaluated on an Indonesian retrieval benchmark.

## Usage

{USAGE}

{HAYSTACK}

## Files

`model.safetensors` was added on 2026-12-06 and is the file to use. `pytorch_model.bin` is the file Haystack saved in {V["saved"]}; it stores the weights under plain BERT names (`encoder.layer.0...`), while `{cls}` expects them under `{"question_encoder" if is_q else "ctx_encoder"}.bert_model.`. When `transformers` loads that file it matches none of the encoder weights and starts the encoder from random ones, with only a warning, so its embeddings are useless for retrieval. `model.safetensors` holds the same weights under the names `{cls}` expects (the BERT pooler, which DPR does not use, is left out). Recent `transformers` versions load `model.safetensors` first, so `from_pretrained` works as shown above. If you downloaded the model before that date, download it again.

## Limitations

- The training data is machine-translated and was not checked by hand, so some questions and passages contain translation errors.
- The passages come from English Wikipedia articles. Retrieval may be weaker on other domains, such as news, social media, legal or medical text.
- The base model is uncased: text is lowercased before encoding.
- Only the in-batch evaluation above is available; there are no corpus-level retrieval numbers.

## Citation

```bibtex
@inproceedings{{karpukhin-etal-2020-dense,
    title = "Dense Passage Retrieval for Open-Domain Question Answering",
    author = "Karpukhin, Vladimir and Oguz, Barlas and Min, Sewon and Lewis, Patrick and Wu, Ledell and Edunov, Sergey and Chen, Danqi and Yih, Wen-tau",
    booktitle = "Proceedings of the 2020 Conference on Empirical Methods in Natural Language Processing (EMNLP)",
    year = "2020",
    publisher = "Association for Computational Linguistics",
    url = "https://aclanthology.org/2020.emnlp-main.550",
    pages = "6769--6781",
}}

@inproceedings{{rajpurkar-etal-2018-know,
    title = "Know What You Don{{'}}t Know: Unanswerable Questions for {{SQ}}u{{AD}}",
    author = "Rajpurkar, Pranav and Jia, Robin and Liang, Percy",
    booktitle = "Proceedings of the 56th Annual Meeting of the Association for Computational Linguistics (Volume 2: Short Papers)",
    year = "2018",
    publisher = "Association for Computational Linguistics",
    url = "https://aclanthology.org/P18-2124",
    pages = "784--789",
}}
""" + ("""
@article{kwiatkowski-etal-2019-natural,
    title = "Natural Questions: A Benchmark for Question Answering Research",
    author = "Kwiatkowski, Tom and Palomaki, Jennimaria and Redfield, Olivia and Collins, Michael and Parikh, Ankur and Alberti, Chris and Epstein, Danielle and Polosukhin, Illia and Devlin, Jacob and Lee, Kenton and Toutanova, Kristina and Jones, Llion and Kelcey, Matthew and Chang, Ming-Wei and Dai, Andrew M. and Uszkoreit, Jakob and Le, Quoc and Petrov, Slav",
    journal = "Transactions of the Association for Computational Linguistics",
    volume = "7",
    year = "2019",
    url = "https://aclanthology.org/Q19-1026",
    pages = "452--466",
}
""" if variant == "multiset" else "") + "```\n"
    d = os.path.join(out, kind)
    os.makedirs(d, exist_ok=True)
    with open(os.path.join(d, "README.md"), "w") as fh:
        fh.write(card)
    print("wrote", os.path.join(d, "README.md"))

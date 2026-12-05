# Reproducing Models in Low-Resource Languages

Reproductions of published models on low-resource languages.

Most papers report their headline numbers on high-resource languages. This repository checks whether those results hold up when the data is scarce, and records exactly what it took to get there.

## What counts as low-resource

A language is low-resource here when the size of its training or evaluation set is what limits the result. Typical cases:

- a few thousand labeled examples
- a small parallel corpus (bitext)
- a few hours of transcribed speech
- a noisy web crawl

## Experiments

| Directory | Language | Model | Status |
| --- | --- | --- | --- |
| [spacy/id-core-web-sm](spacy/id-core-web-sm/) | Indonesian | spaCy `en_core_web_sm`-style pipeline | 0.6.1 published on Hugging Face ([this link](https://huggingface.co/firqaaa/id_core_web_sm)) |
| [spacy/id-core-web-md](spacy/id-core-web-md/) | Indonesian | spaCy `en_core_web_md`-style pipeline (the small model plus word vectors) | 0.2.0 published on Hugging Face ([this link](https://huggingface.co/firqaaa/id_core_web_md)) |
| [spacy/id-core-web-lg](spacy/id-core-web-lg/) | Indonesian | spaCy `en_core_web_lg`-style pipeline (the md recipe with 500,000 word vectors) | 0.1.0 published on Hugging Face ([this link](https://huggingface.co/firqaaa/id_core_web_lg)) |
| [spacy/id-core-web-trf](spacy/id-core-web-trf/) | Indonesian | spaCy `en_core_web_trf`-style pipeline (IndoBERT transformer; much better NER, weaker tagging and parsing than sm) | 0.1.0 published on Hugging Face ([this link](https://huggingface.co/firqaaa/id_core_web_trf)) |

The pipelines are called `id_core_web_sm`, `id_core_web_md`, `id_core_web_lg` and `id_core_web_trf`, after the `en_core_web_*` models they follow. Until 2026-12-04 sm, md and lg were published as `id_core_news_*`; those names still install. (`id_core_news_trf` is an older, unrelated 2024 model; its wheel is kept in the `id_core_web_trf` repo.)

The spaCy pipelines are grouped under [`spacy/`](spacy/); they share code and data through `../id-core-web-sm`, so keep the four folders together.

Each experiment lives in its own directory, with a README that states:

| Field | What it records |
| --- | --- |
| **Language and data** | The language, and how much data was used |
| **Source** | The paper, and the reference code pinned to a specific commit |
| **Result** | The metric the paper reports for that language, next to the number this run produced |

## Naming

- **One language:** `<language>-<model>`, e.g. `jav-nllb-600m`
- **Several languages sharing one setup:** named after the model alone, e.g. `nllb-distilled-600m`

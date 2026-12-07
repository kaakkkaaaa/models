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
| [spacy](spacy/) | Indonesian | Four spaCy pipelines in the style of `en_core_web_sm`, `_md`, `_lg` and `_trf` (`id_core_web_*`) | All four published on Hugging Face; details in [spacy/README.md](spacy/README.md) |
| [setfit-absa](setfit-absa/) | Indonesian | SetFit aspect-based sentiment analysis (SemEval-2014 restaurants and laptops, machine-translated) | Datasets, 8 models and a demo Space published on Hugging Face; details in [setfit-absa/README.md](setfit-absa/README.md) |
| [dpr](dpr/) | Indonesian | Dense Passage Retrieval bi-encoders (single: SQuAD v2.0; multiset: SQuAD v2.0 + Natural Questions, machine-translated) | 4 models and 2 NQ datasets on Hugging Face; training script reconstructed; details in [dpr/README.md](dpr/README.md) |
| [sentence-bert](sentence-bert/) | Indonesian | Sentence-BERT embeddings (`indo-sentence-bert-base`, MultipleNegativesRankingLoss) | Model on Hugging Face since 2022; training script reconstructed, training data unknown; details in [sentence-bert/README.md](sentence-bert/README.md) |
| [setfit-classification](setfit-classification/) | Indonesian | SetFit few-shot text classification on IndoNLU (SmSA, EmoT) and IndoLEM sentiment, with an IndoBERT baseline | Few-shot results in; the Sentence-BERT body does not beat plain IndoBERT; 500-per-class runs postponed; details in [setfit-classification/README.md](setfit-classification/README.md) |

Each experiment lives in its own directory, with a README that states:

| Field | What it records |
| --- | --- |
| **Language and data** | The language, and how much data was used |
| **Source** | The paper, and the reference code pinned to a specific commit |
| **Result** | The metric the paper reports for that language, next to the number this run produced |

## Naming

- **One language:** `<language>-<model>`, e.g. `jav-nllb-600m`
- **Several languages sharing one setup:** named after the model alone, e.g. `nllb-distilled-600m`

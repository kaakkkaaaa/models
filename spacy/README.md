# Indonesian spaCy pipelines

Four Indonesian spaCy pipelines, built the way the English `en_core_web_*` models are: a Universal Dependencies tokenizer, morphologizer, lemmatizer, dependency parser and named entity recognition with the 18 OntoNotes labels.

| Directory | Model | Status |
| --- | --- | --- |
| [id-core-web-sm](id-core-web-sm/) | spaCy `en_core_web_sm`-style pipeline | 0.6.2 published on Hugging Face ([this link](https://huggingface.co/firqaaa/id_core_web_sm)) |
| [id-core-web-md](id-core-web-md/) | spaCy `en_core_web_md`-style pipeline (the small model plus word vectors) | 0.2.1 published on Hugging Face ([this link](https://huggingface.co/firqaaa/id_core_web_md)) |
| [id-core-web-lg](id-core-web-lg/) | spaCy `en_core_web_lg`-style pipeline (the md recipe with 500,000 word vectors) | 0.1.1 published on Hugging Face ([this link](https://huggingface.co/firqaaa/id_core_web_lg)) |
| [id-core-web-trf](id-core-web-trf/) | spaCy `en_core_web_trf`-style pipeline (IndoBERT transformer; much better NER, weaker tagging and parsing than sm) | 0.1.1 published on Hugging Face ([this link](https://huggingface.co/firqaaa/id_core_web_trf)) |

All four are licensed CC BY-NC-SA 4.0 for research use only, because the training data includes the non-commercial IDN Tagged Corpus.

## Names

The pipelines are called `id_core_web_sm`, `id_core_web_md`, `id_core_web_lg` and `id_core_web_trf`, after the `en_core_web_*` models they follow. Until 2026-12-04 sm, md and lg were published as `id_core_news_*`; those names still install. (`id_core_news_trf` is an older, unrelated 2024 model; its wheel is kept in the `id_core_web_trf` repo.)

## Layout

`id-core-web-sm` holds the shared code, data and Python environment. md, lg and trf use them through `../id-core-web-sm` (for example `uv run --project ../id-core-web-sm`), so keep the four folders together.

## Loading several pipelines together

From sm 0.6.2, md 0.2.1, lg 0.1.1 and trf 0.1.1, the packages register their shared custom components only once, so several of them can be imported in one Python process. Earlier releases each registered the components under the same names, so a second import failed with spaCy error E004. The models are unchanged.

## Demo

[`space/`](space/) holds the Gradio app for the Hugging Face Space [`firqaaa/spacy-indonesian`](https://huggingface.co/spaces/firqaaa/spacy-indonesian), which runs all four pipelines: displaCy entities and dependency trees, and a token table.

---
title: Indonesian spaCy pipelines
emoji: 📝
colorFrom: red
colorTo: gray
sdk: gradio
sdk_version: 6.33.0
python_version: "3.12"
app_file: app.py
pinned: false
license: cc-by-nc-sa-4.0
short_description: NER, POS tags and dependency parses for Indonesian
models:
- firqaaa/id_core_web_sm
- firqaaa/id_core_web_md
- firqaaa/id_core_web_lg
- firqaaa/id_core_web_trf
---

# Indonesian spaCy pipelines

A demo of [`id_core_web_sm`](https://huggingface.co/firqaaa/id_core_web_sm), [`id_core_web_md`](https://huggingface.co/firqaaa/id_core_web_md), [`id_core_web_lg`](https://huggingface.co/firqaaa/id_core_web_lg) and [`id_core_web_trf`](https://huggingface.co/firqaaa/id_core_web_trf), Indonesian pipelines in the style of spaCy's `en_core_web_*`. Type Indonesian text and pick a pipeline. The app shows:

- named entities, highlighted with displaCy and listed in a table
- the dependency tree of each sentence
- a token table with lemma, part of speech, morphology, dependency label and head

The pipelines are licensed CC BY-NC-SA 4.0 for research use only. See the model cards for training data and scores.

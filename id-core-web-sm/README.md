# id-core-web-sm

An Indonesian pipeline built the way spaCy's `en_core_web_sm` is: a CPU model with no static vectors. Published on Hugging Face as **[`firqaaa/id_core_news_sm`](https://huggingface.co/firqaaa/id_core_news_sm)** 0.2.0.

Components:
- a tokenizer that follows Universal Dependencies word segmentation;
- tok2vec, a morphologizer, a trainable lemmatizer and a parser;
- senter, disabled as in English;
- ner with the 18 OntoNotes labels, plus rule-based entities.

> **Research use only:** the training data includes the IDN Tagged Corpus (CC BY-NC-SA 4.0), so the model is CC BY-NC-SA 4.0.

| Field | What it records |
| --- | --- |
| **Language and data** | Indonesian (`ind` / spaCy `id`). Parser and tagger: UD GSD + CSUI, 5,131 sentences (~116k words), plus 5,453 IDN POS sentences. NER: NERGRIT + NER UI + NER UGM + truecased NERP, about 11k sentences. See [docs/01-data-inventory.md](docs/01-data-inventory.md). |
| **Source** | `en_core_web_sm` 3.8.0 (Explosion), trained with spaCy 3.8 on OntoNotes 5 + ClearNLP dependency conversion + WordNet 3.0. Reference code: spaCy 3.8.18 (pinned in `uv.lock`). |
| **Result** | GSD test (raw text): UPOS 92.6, LAS 73.9, UAS 83.0, sentence F 86.3. NER F 65–84 on the existing Indonesian test sets, which cover person, organisation and place only. The English model reports LAS 89.9, UAS 91.8, sentence F 90.7, NER F 84.3 (18 labels). |

## Status: Phase 2 done, model published

| Phase | What | Report |
|---|---|---|
| 0 | Sources pinned, licences checked, conventions fixed, test sets frozen, baselines | [01](docs/01-data-inventory.md) · [02](docs/02-conventions.md) · [03](docs/03-ner-guideline.md) · [04](docs/04-test-sets.md) · [baseline metrics](docs/generated/baseline-metrics.md) |
| 1 | UD-style tokenizer, rule entities, truecased NERP, PLACE → GPE/LOC/FAC, LLM place labels tried | [05-phase-1.md](docs/05-phase-1.md) |
| 2 | IDN POS data, silver trees tried, 18 NER labels, pipeline published | [06-phase-2.md](docs/06-phase-2.md) · [model card](model-card/README.md) |

## Current results (id_core_news_sm 0.2.0)

Frozen test sets, raw text, all scores in %.

| UD test set | Token F | UPOS | Feats | Lemma | UAS | LAS | Sent F |
|---|---:|---:|---:|---:|---:|---:|---:|
| GSD | 99.64 | 92.62 | 94.02 | 95.52 | 83.00 | 73.93 | 86.27 |
| CSUI | 98.99 | 94.09 | 94.07 | 89.51 | 79.18 | 68.83 | 87.40 |
| PUD | 99.43 | 92.60 | 90.64 | 79.81 | 80.78 | 65.01 | 88.84 |

| NER test set (scored as PERSON/ORG/PLACE) | Phase 0 | Phase 1 | Phase 2 |
|---|---:|---:|---:|
| NER UI | 84.51 | 83.65 | 83.51 |
| NER UGM | 76.08 | 75.58 | 75.38 |
| NERGRIT | 66.56 | 62.67 | 64.71 |
| Luthfi et al. (2014) Wikipedia gold | 66.54 | 66.92 | 68.13 |
| NERP (truecased from Phase 1) | 11.35 | 74.61 | 71.96 |

The other 13 NER labels have **no human-annotated test set** yet. On the silver dev set (a development guide, not a result), number and date labels score 81–98 F, NORP, LAW and the place labels 80–90, and PRODUCT, EVENT and WORK_OF_ART only 44–54 ([details](docs/06-phase-2.md#6-18-label-ner)).

## Use it

```bash
pip install https://huggingface.co/firqaaa/id_core_news_sm/resolve/main/id_core_news_sm-0.2.0-py3-none-any.whl
```

```python
import spacy

nlp = spacy.load("id_core_news_sm")
doc = nlp("Presiden Joko Widodo meresmikan Bandara Yogyakarta di Kabupaten Kulon Progo pada 28 Agustus 2020.")
print([(e.text, e.label_) for e in doc.ents])
# [('Joko Widodo', 'PERSON'), ('Bandara Yogyakarta', 'FAC'), ('Kabupaten Kulon Progo', 'GPE'), ('28 Agustus 2020', 'DATE')]
```

About 17k words/s on an M3 Pro CPU; 13.7 MB wheel.

## Run it

```bash
uv sync
uv run weasel assets           # download pinned sources (~40 MB)
uv run weasel run phase0       # inventory, conversion, frozen check, baselines
uv run weasel run phase1       # tokenizer, rules, truecasing, PLACE split
uv run weasel run phase2       # IDN POS, 18-label NER, assembled pipeline, wheel
uv run weasel run push-hf      # manual: needs `hf auth login`
```

A few commands sit outside the workflows:
- `freeze` and `gazetteer` are one-time. `freeze` must not be re-run casually ([why](docs/04-test-sets.md)), and `gazetteer` needs the network; its output is committed.
- `silver-trees`, `llm-validate` and `llm-label` are experiments the published model doesn't use.
- `llm-classify-nerp` (Ollama + `qwen3:8b`) is optional: its output, the LLM labels the published model was trained with, is committed as [`mappings/llm/nerp-classified-qwen3-8b.jsonl`](mappings/llm/nerp-classified-qwen3-8b.jsonl), because a rerun with a newer model may give different labels.

## Next

1. Annotate the NER-18 test set (batches 1–2, 931 sentences): [docs/04-test-sets.md](docs/04-test-sets.md).
2. Re-tokenize before applying rules when building NER data, then retrain ([known issue](docs/06-phase-2.md#7-known-issue-rules-ran-on-source-tokens-when-building-training-data)).
3. Get the silver-tree LAS gain (+2.8) without the sentence-F loss.
4. Cleaner PRODUCT / EVENT / WORK_OF_ART training data.

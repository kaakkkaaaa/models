# id-core-web-sm

An Indonesian pipeline built the way spaCy's `en_core_web_sm` is: a CPU model with no static vectors. Version 0.2.0 is published on Hugging Face: [this link](https://huggingface.co/firqaaa/id_core_news_sm).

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
| – | Run-to-run noise over 3 seeds; rule tokenization fix in the NER data | [07-noise-and-rule-fix.md](docs/07-noise-and-rule-fix.md) · [3-seed scores](metrics/seeds/summary.md) |
| – | tok2vec pretraining on Wikipedia + truecased Indo4B: avg LAS +0.9, UPOS +0.3, NER up to +1.7 (not yet released) | [08-pretraining.md](docs/08-pretraining.md) · [3-seed scores](metrics/seeds/summary-pretrain.md) |

## Current results (id_core_news_sm 0.2.0)

Frozen test sets, raw text, all scores in %. Single run (seed 0). Over 3 seeds, scores move by about 0.5 for UPOS/LAS, 3–4 for sentence F and about 2 for NER F ([07](docs/07-noise-and-rule-fix.md#1-run-to-run-noise)).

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

Install the wheel from [this link](https://huggingface.co/firqaaa/id_core_news_sm/resolve/main/id_core_news_sm-0.2.0-py3-none-any.whl):

```bash
pip install <wheel URL>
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
- `seeds` (manual, ~1 h) retrains with 3 seeds and writes mean ± sd to [`metrics/seeds/summary.md`](metrics/seeds/summary.md).
- `prepare-pretrain`, `pretrain` (manual, ~2.5 h) and `seeds-pretrain` build the pretraining text, pretrain tok2vec and score it over 3 seeds; they need `weasel assets --extra` (Wikipedia + the 6 GB Indo4B archive). Pretraining can also run on a Colab GPU ([colab/README.md](colab/README.md)).
- `freeze` and `gazetteer` are one-time. `freeze` must not be re-run casually ([why](docs/04-test-sets.md)), and `gazetteer` needs the network; its output is committed.
- `silver-trees`, `llm-validate` and `llm-label` are experiments the published model doesn't use.
- `llm-classify-nerp` (Ollama + `qwen3:8b`) is optional: its output, the LLM labels the published model was trained with, is committed as [`mappings/llm/nerp-classified-qwen3-8b.jsonl`](mappings/llm/nerp-classified-qwen3-8b.jsonl), because a rerun with a newer model may give different labels.

### LLM steps on a Colab GPU

The LLM commands send requests to Ollama at `OLLAMA_HOST`; without it they use the local Ollama (`127.0.0.1:11434`). To use a Colab GPU instead, the [Pixi](https://pixi.sh) environment in this folder installs the [Google Colab CLI](https://developers.googleblog.com/en/introducing-the-google-colab-cli/). Ollama then runs on the Colab GPU, and an SSH tunnel serves it on your Mac at `127.0.0.1:11435`. The scripts still run locally.

```bash
pixi install                   # once
pixi run colab-up              # T4 + qwen3:8b; or: pixi run colab-up T4 qwen3:14b
pixi run colab-tunnel          # leave running in its own terminal

# in a second terminal
pixi run colab-check           # server version and loaded models, through the tunnel
export OLLAMA_HOST=127.0.0.1:11435
uv run weasel run llm-classify-nerp

pixi run colab-down            # stop the machine; a running one keeps using quota
```

- The first `colab` command asks you to sign in to Google. Tick every permission, and if macOS asks whether `python` may use the keychain, choose *Always Allow*.
- A T4 is about as fast as an M3 Pro for one request at a time, and the scripts send one at a time. It helps most with a larger model: `qwen3:14b` fits in its 16 GB.
- A Colab run can label a few spans differently from a Mac run, even with the same model and temperature 0. `llm-classify-nerp` writes to `corpus/ner18/nerp-classified.jsonl`, and the labels the published model used stay untouched in `mappings/llm/`. The script resumes from spans already in its output, so delete that file first for a clean Colab run.

More tasks and details: [colab/README.md](colab/README.md).

## Next

1. Annotate the NER-18 test set (batches 1–2, 931 sentences): [docs/04-test-sets.md](docs/04-test-sets.md).
2. Release 0.3.0 with the pretrained tok2vec ([08](docs/08-pretraining.md)).
3. Get the silver-tree LAS gain (+2.8) without the sentence-F loss.
4. Cleaner PRODUCT / EVENT / WORK_OF_ART training data.

Compare changes over 3 seeds (`uv run weasel run seeds`); a single run can't separate gains under ~2 NER F points from noise.

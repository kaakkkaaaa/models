# id-core-web-sm

An Indonesian pipeline built the way spaCy's `en_core_web_sm` is: a CPU model with no static vectors. Version 0.6.2 is published on Hugging Face: [this link](https://huggingface.co/firqaaa/id_core_web_sm). A medium variant with word vectors, better NER and better parsing, `id_core_web_md`, is in [`../id-core-web-md`](../id-core-web-md/), and a large one with more vectors and better NER again, `id_core_web_lg`, in [`../id-core-web-lg`](../id-core-web-lg/).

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

## Status: 0.6.2 published (the 0.6.1 models; 0.6.2 only lets several `id_core_web_*` packages load in one process)

| Phase | What | Report |
|---|---|---|
| 0 | Sources pinned, licences checked, conventions fixed, test sets frozen, baselines | [01](docs/01-data-inventory.md) · [02](docs/02-conventions.md) · [03](docs/03-ner-guideline.md) · [04](docs/04-test-sets.md) · [baseline metrics](docs/generated/baseline-metrics.md) |
| 1 | UD-style tokenizer, rule entities, truecased NERP, PLACE → GPE/LOC/FAC, LLM place labels tried | [05-phase-1.md](docs/05-phase-1.md) |
| 2 | IDN POS data, silver trees tried, 18 NER labels, pipeline published | [06-phase-2.md](docs/06-phase-2.md) · [model card](model-card/README.md) |
| – | Run-to-run noise over 3 seeds; rule tokenization fix in the NER data | [07-noise-and-rule-fix.md](docs/07-noise-and-rule-fix.md) · [3-seed scores](metrics/seeds/summary.md) |
| – | tok2vec pretraining on Wikipedia + truecased Indo4B: avg LAS +0.9, UPOS +0.3, NER up to +1.7; released as 0.3.0 | [08-pretraining.md](docs/08-pretraining.md) · [3-seed scores](metrics/seeds/summary-pretrain.md) |
| – | Lemmatizer: one casing convention + fallback for unseen words; case-insensitive lemma +0.6 to +1.4, PUD lemma 80 → 90; released as 0.4.0 | [09-lemmatizer.md](docs/09-lemmatizer.md) · [3-seed scores](metrics/seeds/summary-lemma.md) |
| – | Silver trees + standalone sentence splitter: GSD LAS +1.9 but CSUI −3.9; not adopted | [10-silver-trees.md](docs/10-silver-trees.md) · [3-seed scores](metrics/seeds/summary-silver.md) |
| – | NER-18 test set annotated by an LLM (931 sentences, agreement 0.963, every sentence reviewed); 0.4.1 scores 65.75 F on all 18 labels; the silver dev had overstated it by 15 points | [11-ner18-test.md](docs/11-ner18-test.md) · [scores](metrics/ner18-test/) |
| – | LLM-annotated NER dev set (740 sentences) and 2,000 training sentences: NER-18 test 65.1 → 73.1 (3 seeds); the human-annotated 3-label sets hold or improve; released as 0.5.0 | [12-ner18-claude-data.md](docs/12-ner18-claude-data.md) · [3-seed scores](metrics/seeds/summary-ner18c.md) |
| – | 4,675 more LLM-annotated NER sentences (remaining GSD train + Wikipedia picked for rare labels): NER-18 test 73.1 → 75.9 (3 seeds); human 3-label sets hold or improve; LLM-only training rejected (−8 to −22 on human data); released as 0.6.0 | [12 §5–6](docs/12-ner18-claude-data.md#6-second-batch-and-release-060) · [3-seed scores](metrics/seeds/summary-ner18c-all.md) |
| – | spaCy's quickstart config (one shared tok2vec, no pretraining) on the 0.6.1 data: 60% faster and half the size, but LAS −5 to −6.6 and NER-18 −3.4 on the tests; with this project's tokenizer and rules still −2.4 to −5 LAS; not adopted | [15](docs/15-quickstart-config.md) · [3-seed scores](metrics/seeds/summary-quickstart.md) |
| – | NERGRIT check: only 9% of its errors are convention differences; the rest is gold noise and real model errors. A third LLM-annotated batch (2,000 Wikipedia sentences for PRODUCT and entertainment/company names) helped on the dev set but was flat on the tests; not released | [14](docs/14-nergrit-check.md) |
| – | NER-18 test batch 3 (PUD, 1,000 sentences) annotated by an LLM: 0.6.0 recipe 70.4 F (0.4.1: 61.2). Rules aligned with guideline v0.2 (`conventions="v0.2"`): +1.0 on the LLM-annotated dev set, about +1 on both NER-18 tests; released as 0.6.1. Optional human-check packet prepared | [13](docs/13-pud-rules-human-check.md) |
| – | Lemma rule for reduplications seen in training (`toko-toko` → `toko`): case-insensitive lemma +0.3 GSD, +0.1 CSUI, +0.3 PUD; nothing else changes; released as 0.4.1 | [09-lemmatizer.md §5](docs/09-lemmatizer.md#5-follow-up-reduplication-of-seen-words) · [3-seed scores](metrics/seeds/summary-redup.md) |

## Current results (id_core_web_sm 0.6.1)

Frozen test sets, raw text, all scores in %. The released pipeline: a single run (seed 0). Over 3 seeds, scores move by about 0.5 for UPOS/LAS, 3–4 for sentence F and about 2 for NER F ([07](docs/07-noise-and-rule-fix.md#1-run-to-run-noise)).

| UD test set | Token F | UPOS | Feats | Lemma | Lemma (case-insensitive) | UAS | LAS | Sent F |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| GSD | 99.64 | 93.30 | 94.32 | 80.40 | 97.92 | 84.27 | 75.40 | 88.42 |
| CSUI | 98.99 | 94.55 | 94.59 | 92.56 | 96.83 | 78.85 | 68.89 | 85.44 |
| PUD | 99.43 | 93.16 | 91.23 | 90.43 | 92.09 | 81.79 | 66.82 | 90.79 |

Since 0.4.0, proper-noun lemmas keep their case (UD/spaCy style), like the CSUI and PUD gold; GSD's gold lowercases every lemma, so its case-sensitive lemma score is low for convention reasons only ([09](docs/09-lemmatizer.md)). 0.4.1 differs from 0.4.0 only in lemmas: full reduplications seen in training now get the lemma of their half ([09 §5](docs/09-lemmatizer.md#5-follow-up-reduplication-of-seen-words)).

| NER test set (scored as PERSON/ORG/PLACE) | Phase 0 | Phase 1 | 0.2.0 | 0.4.1 | 0.5.0 | 0.6.x |
|---|---:|---:|---:|---:|---:|---:|
| NER UI | 84.51 | 83.65 | 83.51 | 83.44 | 84.56 | 84.24 |
| NER UGM | 76.08 | 75.58 | 75.38 | 76.28 | 76.76 | 76.34 |
| NERGRIT | 66.56 | 62.67 | 64.71 | 63.25 | 66.32 | 68.00 |
| Luthfi et al. (2014) Wikipedia gold | 66.54 | 66.92 | 68.13 | 69.77 | 71.89 | 72.57 |
| NERP (truecased from Phase 1) | 11.35 | 74.61 | 71.96 | 72.72 | 73.96 | 73.97 |

0.6.0 has the 0.4.1 UD model and a new NER model, trained on the older NER datasets plus 6,675 LLM-annotated sentences, and chosen on an LLM-annotated dev set together with the human-annotated NER dev splits ([12](docs/12-ner18-claude-data.md)). Over 3 seeds its recipe is −0.3 / +0.4 / +1.0 / +1.4 / −0.4 on these five sets against 0.5.0's, and +1.5 / +0.6 / +2.1 / +3.0 / −0.6 against 0.4.1's. 0.4.1 had the same NER model as 0.3.0, which differs from 0.2.0 in tok2vec pretraining and the rule tokenization fix. Over 3 seeds the 0.3.0 recipe averages +0.9 LAS and +0.3 UPOS over the three UD sets, and GSD sentence F +2.4. NER changes range from −1.2 (NER UI) to +1.7 F ([08](docs/08-pretraining.md#3-results)). Single NER runs vary by ±1–2 F, as NERGRIT shows here.

**All 18 labels: the NER-18 test set** (UD GSD + CSUI test, 931 sentences, 2,675 entities; **annotated by an LLM, not human-verified**, [11](docs/11-ner18-test.md)). 0.6.1 scores **76.67 F** (3 seeds: 76.80), against 75.50 for 0.6.0, 72.67 for 0.5.0, 65.75 for 0.4.1 and 63.09 for 0.2.0. By label:

| Group | Labels (F) |
|---|---|
| Numbers and dates | PERCENT 99, MONEY 98, ORDINAL 89, DATE 87, CARDINAL 86, QUANTITY 78, TIME 63 (10 mentions) |
| Names, frequent | GPE 80, PERSON 79, ORG 65 |
| Names, rare | LANGUAGE 76, LOC 59, NORP 54, FAC 51, LAW 42, EVENT 39, WORK_OF_ART 31, PRODUCT 27 |

The NER-18 test's batch 3 (UD PUD test, 1,000 translated sentences, LLM-annotated) is reported separately: 0.6.1 scores **70.56** (3 seeds: 71.31), against 69.69 for 0.6.0 ([13](docs/13-pud-rules-human-check.md)).

The silver dev set had put 0.4.1 at 80.8: it was labelled by the same LLM + rule process as the training data and overstated every label, the rare ones most ([11 §3](docs/11-ner18-test.md#3-results)). Since 0.5.0, NER checkpoints are chosen on an LLM-annotated dev set instead. Since 0.6.0, the human-annotated NER dev splits are used too: an LLM-only dev set preferred a model that lost 8–22 points on human-annotated data ([12 §6](docs/12-ner18-claude-data.md#6-second-batch-and-release-060)).

## Use it

Install the wheel from [this link](https://huggingface.co/firqaaa/id_core_web_sm/resolve/main/id_core_web_sm-0.6.2-py3-none-any.whl):

```bash
pip install <wheel URL>
```

```python
import spacy

nlp = spacy.load("id_core_web_sm")
doc = nlp("Susi Susanti meraih medali emas Olimpiade Barcelona 1992 untuk Indonesia. "
          "Bandara Internasional Yogyakarta di Kabupaten Kulon Progo diresmikan pada 28 Agustus 2020 "
          "dengan biaya Rp 11 triliun.")
print([(e.text, e.label_) for e in doc.ents])
# [('Susi Susanti', 'PERSON'), ('Olimpiade Barcelona 1992', 'EVENT'), ('Indonesia', 'GPE'),
#  ('Bandara Internasional Yogyakarta', 'FAC'), ('Kabupaten Kulon Progo', 'GPE'),
#  ('28 Agustus 2020', 'DATE'), ('Rp 11 triliun', 'MONEY')]
```

About 17k words/s on an M3 Pro CPU; 13.7 MB wheel.

## Run it

```bash
uv sync
uv run weasel assets           # download pinned sources (~40 MB)
uv run weasel run phase0       # inventory, conversion, frozen check, baselines
uv run weasel run phase1       # tokenizer, rules, truecasing, PLACE split
uv run weasel run phase2       # IDN POS, 18-label NER, the 0.2.0 pipeline
uv run weasel assets --extra   # Wikipedia dump + Indo4B archive (~6.6 GB)
uv run weasel run prepare-pretrain
uv run weasel run pretrain     # ~2.5 h on an Apple-silicon Mac, or on Colab (colab/README.md)
uv run weasel run release      # 3-seed check, the 0.3.0 pipeline, wheel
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

1. ~~Annotate the NER-18 test set~~: done by an LLM ([11](docs/11-ner18-test.md)), batch 3 (PUD) included ([13](docs/13-pud-rules-human-check.md)). A human check of a sample is optional (packet in `annotation/ner-test/human-check/`).
2. ~~More pretraining~~: a second pass and a `PretrainVectors` pass on the fastText vectors were both tried, not adopted ([08, follow-up](docs/08-pretraining.md#follow-up-a-second-pass-and-the-pretrainvectors-objective-not-adopted)). Its CSUI gain shrinks to +0.6 LAS over 5 seeds, within noise.
3. ~~Silver trees with a separate sentence splitter~~: tried, not adopted ([10](docs/10-silver-trees.md)). Choosing the `senter` on held-out CSUI as well: not adopted either ([10, follow-up](docs/10-silver-trees.md#follow-up-choosing-the-senter-on-held-out-csui-too-not-adopted)).
4. ~~More LLM-annotated NER training data~~: done, released as 0.6.0 ([12 §6](docs/12-ner18-claude-data.md#6-second-batch-and-release-060)). Rules v0.2 released as 0.6.1 ([13](docs/13-pud-rules-human-check.md)). Not adopted: retraining on v0.2 rule labels (+0.1; [13 §4](docs/13-pud-rules-human-check.md#4-retraining-on-v02-rule-labels-not-released)), a third LLM-annotated batch (flat on the tests; [14 §6](docs/14-nergrit-check.md#6-a-third-claude-batch-aimed-at-the-real-errors-not-released)) and more weight on the old human-annotated data (a trade-off between dev sets; [14 §7](docs/14-nergrit-check.md#7-more-weight-on-the-older-human-annotated-data-not-adopted)).
5. ~~Check whether NERGRIT's low score is an annotation-convention mismatch~~: mostly not; conventions explain 9% of the errors, and normalising NERGRIT's training labels wasn't adopted ([14](docs/14-nergrit-check.md)).

Compare changes over 3 seeds (`uv run weasel run seeds`); a single run can't separate gains under ~2 NER F points from noise.

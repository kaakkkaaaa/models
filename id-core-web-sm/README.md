# id-core-web-sm

An Indonesian pipeline built the way spaCy's `en_core_web_sm` is: a CPU model with no static vectors. Components: UD-style tokenizer, tok2vec, morphologizer, trainable lemmatizer, parser, senter (disabled, as in English), ner, and rule-based number/date/law entities.

| Field | What it records |
| --- | --- |
| **Language and data** | Indonesian (`ind` / spaCy `id`). Parser and tagger: UD GSD + CSUI, 5,131 sentences (~116k words). NER: NERGRIT + NER UI + NER UGM + truecased NERP, about 11k sentences. See [docs/01-data-inventory.md](docs/01-data-inventory.md). |
| **Source** | `en_core_web_sm` 3.8.0 (Explosion), trained with spaCy 3.8 on OntoNotes 5 + ClearNLP dependency conversion + WordNet 3.0. Reference code: spaCy 3.8.18 (pinned in `uv.lock`). |
| **Result** | GSD test (raw text): UPOS 93.1, LAS 73.5, UAS 82.6, sentence F 87.2. NER F 63–84 depending on test set (below). The English model reports LAS 89.9, UAS 91.8, sentence F 90.7, NER F 84.3 (18 labels). |

## Status: Phase 1 done

| Phase | What | Report |
|---|---|---|
| 0 | Sources pinned, licences checked, conventions fixed, test sets frozen, baselines | [01](docs/01-data-inventory.md) · [02](docs/02-conventions.md) · [03](docs/03-ner-guideline.md) · [04](docs/04-test-sets.md) · [baseline metrics](docs/generated/baseline-metrics.md) |
| 1 | UD-style tokenizer, rule entities, truecased NERP, PLACE → GPE/LOC/FAC, LLM labelling tried | [05-phase-1.md](docs/05-phase-1.md) |

## Current results

Frozen test sets, raw text, all scores in %. Change since Phase 0 in brackets.

| UD test set | UPOS | Feats | Lemma | UAS | LAS | Sent F |
|---|---:|---:|---:|---:|---:|---:|
| GSD | 93.11 (+1.58) | 94.59 (+1.81) | 95.73 (+1.78) | 82.63 (+4.12) | 73.45 (+2.70) | 87.21 (+0.30) |
| CSUI | 92.26 (+0.83) | 92.39 (+0.65) | 86.51 (±0) | 77.79 (+3.89) | 64.84 (+3.74) | 85.98 (−3.68) |
| PUD | 91.48 (+1.52) | 89.44 (+1.36) | 79.54 (+0.47) | 80.13 (+4.14) | 63.75 (+2.68) | 91.56 (−0.75) |

| NER test set | F scored as PERSON/ORG/PLACE | F split labels\* | Phase 0 F |
|---|---:|---:|---:|
| NER UI | 83.65 | 86.48 | 84.51 |
| NER UGM | 75.58 | 77.90 | 76.08 |
| NERGRIT | 62.67 | 72.54 | 66.56 |
| Luthfi et al. (2014) Wikipedia gold | 66.92 | 69.13 | 66.54 |
| NERP (truecased) | 74.61 | – | 11.35 |

\* PERSON/ORG/GPE/LOC/FAC, scored only on place spans the rules can resolve (optimistic). The rule entities (DATE, TIME, MONEY, PERCENT, QUANTITY, ORDINAL, CARDINAL, LAW) have no test set until the NER-18 annotation is done.

**Main trade-off:** splitting PLACE into GPE/LOC/FAC leaves 15–30% of training place spans unlabelled, which costs 1–5 F when scored as PLACE. An earlier model that kept one PLACE label scored NERGRIT 67.8 and NER UI 85.0. LLM labels for those spans were tried and not adopted ([why](docs/05-phase-1.md#5-llm-labels-for-the-remaining-place-spans-not-adopted)).

## Use it

```python
import sys; sys.path.insert(0, "scripts")
import id_tokenizer, id_rules  # register the custom tokenizer and rule component
import spacy

nlp = spacy.load("training/id_core_web_sm")
doc = nlp("Presiden Joko Widodo meresmikan Bandara Yogyakarta di Kabupaten Kulon Progo pada 28 Agustus 2020.")
print([(e.text, e.label_) for e in doc.ents])
# [('Joko Widodo', 'PERSON'), ('Bandara Yogyakarta', 'FAC'), ('Kabupaten Kulon Progo', 'GPE'), ('28 Agustus 2020', 'DATE')]
```

About 17k words/s on an M3 Pro CPU, 16 MB on disk.

## Run it

```bash
uv sync
uv run weasel assets           # download pinned sources (~40 MB)
uv run weasel run phase0       # inventory, conversion, frozen check, baselines
uv run weasel run phase1       # tokenizer, rules, truecasing, PLACE split, final NER, assembled pipeline
```

`freeze` and `gazetteer` are one-time commands outside the workflows. `freeze` must not be re-run casually ([why](docs/04-test-sets.md)), and `gazetteer` needs network access; its output is committed. The LLM step is optional (`llm-validate`, `llm-label`) and needs Ollama with `qwen3:8b`.

## Next

1. Annotate the NER-18 test set (batches 1–2, 931 sentences): [docs/04-test-sets.md](docs/04-test-sets.md).
2. Recover place recall: two-model LLM agreement, or a person checking the 1,643 unresolved span names.
3. More ORG data. ORG is the weakest label (43–82 F).
4. Parser: silver trees from several parsers that agree, and resolving the GSD/CSUI segmentation conflict.

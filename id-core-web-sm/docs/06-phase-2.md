# 06 · Phase 2 report

Phase 2 added POS data, tried silver parse trees, extended NER to all 18 OntoNotes labels, and published the pipeline as [`firqaaa/id_core_news_sm`](https://huggingface.co/firqaaa/id_core_news_sm) 0.2.0.

Decisions recorded with the user:
- **The model is research-only**, so the non-commercial IDN Tagged Corpus may be used. The published model is CC BY-NC-SA 4.0.
- **The new NER labels were developed against a *silver* dev set** (gold PERSON/ORG/place spans plus rule and LLM labels), because no human-annotated 18-label test set exists yet. Silver-dev scores are a guide for development, not results.

All other numbers are on the frozen test sets ([04](04-test-sets.md)), from single training runs. A later 3-seed check ([07](07-noise-and-rule-fix.md#1-run-to-run-noise)) measured the noise: about 0.5 for UPOS/LAS, 3–4 for sentence F and about 2 for NER F per test set.

## Summary

| Step | Kept? | Effect (average over GSD / CSUI / PUD test unless noted) |
|---|---|---|
| 1. IDN Tagged Corpus as POS data | **Yes** | UPOS +0.82, LAS +1.91, sentence F −0.74 |
| 2. Silver trees (spaCy + Stanza agreement) | No | LAS +2.41 but sentence F −3.85 |
| 3. Silver trees + IDN | No | LAS +2.78 but sentence F −3.62 |
| 4. Rules for NORP, LANGUAGE, EVENT, WORK_OF_ART | **Yes** | 41/41 guideline cases; sample precision 73–87% |
| 5. LLM classification of NERP's marked spans | **Yes** | ~70–80% accurate; gives PRODUCT/EVENT/WORK_OF_ART training data |
| 6. 18-label NER model | **Yes** | Existing labels within ±1 F of Phase 1 on 4 of 5 frozen sets |
| 7. Rules may fix split date/number/law spans | **Yes** | LAW +13.9, MONEY +9.4 on silver dev |

## 1. IDN Tagged Corpus as POS data

[`scripts/convert_idn_pos.py`](../scripts/convert_idn_pos.py) re-segments the corpus to UD words, maps tags to UPOS and fills in UD features. It produced 5,453 sentences (130k tokens). 616 sentences were dropped because they are in UD train/dev (CSUI was built from the same corpus), and 390 because they are in a frozen test set.

The first version *lowered* GSD UPOS by 1.6. Diagnosing on GSD **dev** turned up two causes:
- **An empty `_` label.** Parts of IDN's space-containing tokens (`laba bersih`) had no POS, and spaCy turned them into an empty label, which the model then predicted 73 times for nouns. Fix: drop those sentences (3,571).
- **Convention conflicts.** The word table came from CSUI, which tags `untuk`/`dengan` SCONJ where GSD uses ADP. Fix: frequent words with a dominant UD tag keep that tag.

| Change vs Phase 1 | UPOS | Feats | Lemma | UAS | LAS | Sent F |
|---|---:|---:|---:|---:|---:|---:|
| GSD | −0.49 | −0.57 | −0.20 | +0.37 | +0.48 | −0.94 |
| CSUI | +1.83 | +1.68 | +3.00 | +1.39 | +3.99 | +1.42 |
| PUD | +1.12 | +1.20 | +0.27 | +0.65 | +1.27 | −2.71 |

## 2–3. Silver trees (not adopted)

The 38,538 SINGGALANG Wikipedia sentences (frozen test sentences removed) were parsed by our model and by Stanza's GSD model ([`scripts/silver_ud.py`](../scripts/silver_ud.py), [`scripts/stanza_parse.py`](../scripts/stanza_parse.py)). Given gold words, Stanza scores LAS 81.0 on GSD, 54.8 on CSUI and 69.7 on PUD. It is much better than ours on GSD-style text but weak on CSUI.

The two parsers agree on 80% of arcs, but on only 3.3% of whole trees. So the silver data uses *partial* trees: sentences with ≥ 90% agreement (7,136), keeping only the agreed arcs.

| Variant (average change vs Phase 1) | UPOS | LAS | Sent F |
|---|---:|---:|---:|
| Silver, one sentence per document | +0.46 | +2.41 | −3.85 |
| Silver grouped 10 per document | −0.57 | −3.15 | −8.47 |
| Silver (one per doc) + IDN | +0.81 | +2.78 | −3.62 |
| **IDN only (chosen)** | +0.82 | +1.91 | −0.74 |

Silver trees give the largest LAS gains. But thousands of one-sentence documents weaken sentence segmentation, and grouping partial trees lets arcs cross sentence boundaries. Silver + IDN didn't beat IDN alone on all three measures, so it wasn't adopted. Recovering sentence F, for example by training the `senter` separately or by mixing in boundary-only documents, would make the +2.8 LAS available.

## 4. Rules for the four missing name labels

Added to [`scripts/id_rules.py`](../scripts/id_rules.py):

| Label | Rule | Sample precision (my review) |
|---|---|---|
| NORP | lowercase head (`suku`, `warga`, `umat`, ...) + Name, or a known word (`Muslim`, `Tionghoa`, `WNI`) | ~55% at first, ~85% after requiring a lowercase head and excluding place-name starters |
| LANGUAGE | `bahasa`/`berbahasa` + Name | ~87% |
| EVENT | capitalised head (`Piala`, `Liga`, `Festival`, `Perang`, ...) + name/year; election + year | ~85% |
| WORK_OF_ART | `film`/`lagu`/`novel`/... + quoted title or ≥ 2 capitalised words | ~73% |

## 5. LLM: open extraction failed, classification works

Asking Qwen3 8B to *find* NORP/PRODUCT/EVENT/WORK_OF_ART/LANGUAGE in raw sentences was mostly wrong (countries as NORP, `teknologi` as PRODUCT, a ministry as WORK_OF_ART), so it was dropped.

Instead, the LLM classifies spans that NERP's annotators already marked but our schema had left missing: its IND and EVT spans, and the ORG spans neutralised in Phase 1 ([`scripts/llm_ner.py`](../scripts/llm_ner.py) `classify-missing`). Model: Ollama `qwen3:8b`, digest `500a1f067a9f`, temperature 0, thinking off. The labels the published model was trained with are committed as [`mappings/llm/nerp-classified-qwen3-8b.jsonl`](../mappings/llm/nerp-classified-qwen3-8b.jsonl) (span text + label only), so the NER data can be rebuilt exactly without rerunning the LLM. It handled 2,998 distinct spans in about 30 minutes: 1,266 ORG, 695 PRODUCT, 487 EVENT, 312 WORK_OF_ART, 40 DATE and 198 OTHER. OTHER answers stay missing. From a sample, about 70–80% are right; the typical errors are companies or bands as WORK_OF_ART and cinema chains as PRODUCT.

## 6. 18-label NER

Training data = Phase 1 gold labels + classified NERP spans + rule entities ([`build-ner18`](../project.yml)).

| Frozen test set | Phase 1 F (5 labels) | 18-label model F |
|---|---:|---:|
| NERGRIT (scored as PERSON/ORG/PLACE) | 62.67 | 64.71 |
| NER UI | 83.65 | 83.51 |
| NER UGM | 75.58 | 75.38 |
| Luthfi Wikipedia gold | 66.92 | 68.13 |
| NERP (truecased) | 74.61 | 71.96 |

The NERP drop is expected. The model now predicts ORG on NERP text, and the NERP test set doesn't annotate ORG.

**Silver dev** (1,362 sentences; a guide only), final pipeline: overall F 79.3.

| Label | F | Label | F | Label | F |
|---|---:|---|---:|---|---:|
| PERCENT | 98.0 | LAW | 88.9 | LOC | 80.0 |
| TIME | 94.9 | GPE | 86.2 | PERSON | 78.7 |
| QUANTITY | 91.5 | DATE | 83.2\* | ORG | 73.1 |
| CARDINAL | 91.0 | FAC | 81.5 | LANGUAGE | 66.7 (1 example) |
| ORDINAL | 90.4 | MONEY | 80.6 | WORK_OF_ART | 54.4 |
| NORP | 90.3 | | | PRODUCT | 49.2 |
| | | | | EVENT | 44.2 |

\* See the known issue below. The silver DATE labels are incomplete, so this number is too low.

## 7. Known issue: rules ran on source tokens when building training data

When the 18-label data was built, the rules ran on each NER source's original tokens. In those, `23/3/2016` is one token, so the bracketed-date pattern `Senin (23/3/2016)` never matched, and the silver labels have `Senin` alone. At runtime the UD-style tokenizer splits the date and the rule matches. That is why the final pipeline lets a longer rule span replace rule-type entities it fully covers: it fixes `UU No. 2 Tahun 2012` (previously LAW + DATE + DATE) and `Senin (23/3/2016)`. **Fixed after release** ([07](07-noise-and-rule-fix.md#2-rule-tokenization-fix)): `merge-v2` now runs the rules on the pipeline tokenization. Over 3 seeds the retrained model is within noise of 0.2.0.

## Published model

[`firqaaa/id_core_news_sm`](https://huggingface.co/firqaaa/id_core_news_sm) 0.2.0 replaces 0.0.4; the older version stays in the Hub repo's history.
- Install: `pip install https://huggingface.co/firqaaa/id_core_news_sm/resolve/main/id_core_news_sm-0.2.0-py3-none-any.whl`. Tested in a clean environment.
- The wheel bundles the custom tokenizer and rule component.
- The old-style filename `id_core_news_sm-any-py3-none-any.whl` is kept for old links, but current pip rejects it, as it would have for 0.0.4.

## Next

1. **A human-annotated NER-18 test set** ([04](04-test-sets.md)). It's the only way to report 18-label results.
2. ~~Fix the rule tokenization issue (section 7) and retrain the NER model.~~ Done ([07](07-noise-and-rule-fix.md)).
3. Get the silver-tree LAS gain (+2.8) without losing sentence F.
4. More, and cleaner, PRODUCT / EVENT / WORK_OF_ART data. These are the weakest labels.

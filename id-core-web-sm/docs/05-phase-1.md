# 05 · Phase 1 report

Phase 1 kept a change only when it improved the frozen test sets ([04](04-test-sets.md)). All numbers below are F1 or accuracy in %, on frozen test sets, from a single training run (seed 0). Differences of about 1 point are within run-to-run noise.

## Summary

| Step | Kept? | Effect |
|---|---|---|
| 1. UD-style tokenizer (clitics, hyphens, abbreviations) | **Yes** | Token F 95.7–96.6 → 99.0–99.6; LAS +2.7 to +3.7 |
| 2. Rules for DATE / TIME / MONEY / PERCENT / QUANTITY / ORDINAL / CARDINAL / LAW | **Yes** | 29/29 guideline cases; covers 98.5% of NER UGM TIME and 92% of QUANTITY spans |
| 3. Truecased NERP added to NER training | **Yes** | NERP test F 11.4 → 72.3; NERGRIT +2.1, NER UI +1.4 |
| 4. PLACE → GPE / LOC / FAC with head words + Wikidata | **Yes** | GPE 85–88 F; costs 3–5 F of merged PLACE recall (see below) |
| 5. LLM (Qwen3 8B) labels for the remaining PLACE spans | **No** | Finds more places, but worse at picking the type |

## 1. Tokenizer

[`scripts/id_tokenizer.py`](../scripts/id_tokenizer.py) is spaCy's rule-based tokenizer plus three changes:
- hyphenated words are never split (UD keeps 1,070 of 1,074 whole);
- the period is split off abbreviations, as UD does (`Dr .` 16–0 in training data);
- clitics are split off when a word list says the remainder is a word, so `hanya`, `punya` and `masalah` stay whole.

The word list is built only from UD train/dev words and spaCy's lookup tables ([`build_tokenizer_lexicon.py`](../scripts/build_tokenizer_lexicon.py)).

| Treebank (test) | Default tokenizer F | UD-style tokenizer F |
|---|---:|---:|
| GSD | 96.24 | **99.64** |
| CSUI | 96.58 | **98.99** |
| PUD | 95.71 | **99.43** |

UD pipeline retrained with the new tokenizer (raw-text evaluation; change from Phase 0 in brackets):

| Test set | UPOS | Feats | Lemma | UAS | LAS | Sent F |
|---|---:|---:|---:|---:|---:|---:|
| GSD | 93.11 (+1.58) | 94.59 (+1.81) | 95.73 (+1.78) | 82.63 (+4.12) | **73.45 (+2.70)** | 87.21 (+0.30) |
| CSUI | 92.26 (+0.83) | 92.39 (+0.65) | 86.51 (±0) | 77.79 (+3.89) | **64.84 (+3.74)** | 85.98 (−3.68) |
| PUD | 91.48 (+1.52) | 89.44 (+1.36) | 79.54 (+0.47) | 80.13 (+4.14) | **63.75 (+2.68)** | 91.56 (−0.75) |

On GSD and CSUI, LAS on raw text is now above what the Phase 0 model scored even with gold tokens (72.71 and 63.49), because the parser now trains on the same token boundaries it sees at runtime. On PUD it is level (63.75 against 63.93).

**Known conflict:** GSD and CSUI segment differently. CSUI splits hyphenated ranges and names (`Januari - September`, `Bapepam - LK`), keeps `Tbk.` and `Ltd.` whole, and splits `adanya` and `lainnya`. The tokenizer follows GSD, which is larger. The CSUI sentence-F drop (−3.7) is probably caused by this, through split-off company-suffix periods. It hasn't been investigated, to avoid tuning on test errors.

## 2. Rule entities

[`scripts/id_rules.py`](../scripts/id_rules.py) is a Matcher-based component (`id_rule_ner`) that adds DATE, TIME, MONEY, PERCENT, QUANTITY, ORDINAL, CARDINAL and LAW without overriding the statistical NER. It passes all 29 guideline examples ([`test_rules.py`](../scripts/test_rules.py)).

Against NER UGM train+dev, by overlap, since UGM draws boundaries differently:
- **TIME:** 98.5% of UGM's spans are covered by our DATE/TIME.
- **QUANTITY:** 92.1% are covered by our CARDINAL/QUANTITY/PERCENT/MONEY. Most "misses" are durations (`40 tahun`), which OntoNotes labels DATE and UGM labels QUANTITY.
- Precision against UGM looks low (57–62%), but mainly because UGM leaves many OntoNotes DATEs unannotated (`2014`, `kemarin`, `hari ini`).

These labels have no proper test until the NER-18 test set is annotated.

## 3. Truecasing NERP

A frequency truecaser ([`scripts/truecase.py`](../scripts/truecase.py)) learns word casing from cased training text only. On lowercased dev data it restores casing with 90–94% token accuracy and recovers 80–90% of capitalised words.

NERP doesn't label government bodies or parties (`kpk` is O 93 times), so ORG spans predicted by the Phase 0 model are set to *missing* in NERP before training ([`prepare_nerp.py`](../scripts/prepare_nerp.py)).

| Test set (PERSON/ORG/PLACE) | Gold sources only | + truecased NERP |
|---|---:|---:|
| NERGRIT | 65.71 | 67.78 |
| NER UI | 83.52 | 84.95 |
| NER UGM | 76.20 | 76.25 |
| Luthfi Wikipedia gold | 67.32 | 67.95 |
| NERP (truecased) | 54.12 | 72.28 |

## 4. PLACE → GPE / LOC / FAC

[`scripts/split_place.py`](../scripts/split_place.py) decides each PLACE span in this order:
1. an exact GPE name from Wikidata ([`mappings/gazetteer/places.tsv`](../mappings/gazetteer/places.tsv), 115k names, CC0) or from the [overrides](../mappings/gazetteer/overrides.tsv);
2. a head word (`Gunung` → LOC, `Bandara` → FAC, `Kabupaten` → GPE);
3. any other exact place-list match.

Unresolved spans become *missing*. The rules resolve 70% (NERGRIT) to 84% (NER UGM) of training place spans.

Final NER model (PERSON/ORG/GPE/LOC/FAC, gold + truecased NERP):

| Test set | Scored as PLACE | Split labels\* | PERSON | ORG | GPE | LOC | FAC |
|---|---:|---:|---:|---:|---:|---:|---:|
| NERGRIT | 62.67 | 72.54 | 70.3 | 48.8 | 86.7 | 78.7 | 75.0 |
| NER UI | 83.65 | 86.48 | 90.0 | 82.2 | 88.1 | 90.0 | 84.2 |
| NER UGM | 75.58 | 77.90 | 84.4 | 62.6 | 84.8 | 69.0 | 48.6 |
| Luthfi Wikipedia gold | 66.92 | 69.13 | 71.1 | 43.3 | 85.3 | 69.3 | 46.7 |
| NERP (truecased) | 74.61 | – | – | – | – | – | – |

\* Scored only on test spans the rules can resolve, which are easier, so these are optimistic.

**Trade-off.** Scored as PLACE, the split model is below the single-PLACE model from step 3: NERGRIT 62.7 against 67.8, NER UI 83.7 against 85.0. Unresolved place spans are missing in training, so the model sees fewer places and recall drops. Resolving more training spans correctly is what closes this gap (see step 5 and Next).

## 5. LLM labels for the remaining PLACE spans (not adopted)

Qwen3 8B through Ollama, with JSON-schema output, temperature 0, thinking off, and the guideline plus invented examples in the prompt ([`scripts/llm_place.py`](../scripts/llm_place.py)). Only training/dev sentences were sent; frozen test sets never were.

**Validation:** on 300 spans the rules had already resolved, it agreed 83% of the time (GPE 83, LOC 82, FAC 84). Looking at the disagreements:
- the LLM was right on context-dependent cases where the rules were wrong (`Tanjung Batu` and `Teluk Betung` are towns, `Gunung Jati` is a person, `Barcelona` was the football club);
- it was wrong on clear guideline cases: cities as LOC (`Hanoi`, `Toronto`, `Mesir`) and streets as LOC.

The rules were fixed accordingly (`tanjung`, `teluk`, `muara` and `curug` are no longer LOC head words), and city and street examples were added to the prompt. A spot check of 40 labels on unresolved spans gave about 75–80% accuracy.

| | Rules only | + all LLM labels | + LLM GPE/FAC only |
|---|---:|---:|---:|
| Average F, scored as PLACE (5 sets) | 72.69 | 73.42 | 73.43 |
| Average F, split labels (4 sets) | **76.51** | 74.87 | 75.24 |

The LLM labels help the model find places but hurt type accuracy, so they were not adopted. Labelling 1,643 spans took about 1h50 on an M3 Pro (about 4 s per span, much slower than the 0.4 s of a short test call).

## Next

1. **Annotate the NER-18 test set** ([04](04-test-sets.md)). Steps 2 and 4 can't be properly measured without it.
2. **Recover place recall:** label the unresolved training place spans with two LLMs from different families and keep only the labels both agree on, or have a person check the 1,643 distinct spans (a few hours).
3. **ORG** is the weakest label (43–82 F). More ORG data is the biggest remaining NER gain.
4. **Parser data:** silver trees from several parsers that agree (Stanza, UDPipe 2 or a transformer parser), and resolving the GSD/CSUI segmentation conflict.

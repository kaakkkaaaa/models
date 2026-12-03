# 11 · The NER-18 test set, annotated by an LLM

The 18-label NER test set planned in [04](04-test-sets.md) is now annotated: UD GSD test and CSUI test (batches 1 and 2), **931 sentences and 2,675 entities**. The user chose not to wait for human annotators. Instead, an LLM annotated it, following the protocol in [04](04-test-sets.md): independent first passes, a blind second pass for agreement, and a reviewer who checks every sentence.

**It is not human-verified.** Every score on it is reported as "NER-18 test (LLM-annotated)". It is a frozen test set like the others: it is never used for training, model selection or rule writing. If humans review it later, everything is re-scored.

Batch 3 (PUD, 1,000 translated sentences) was annotated later and is kept as a separate test file ([13](13-pud-rules-human-check.md)).

## 1. Process

| Step | What | Output |
|---|---|---|
| 1. First pass | 7 independent LLM subagents, one per chunk of 124–140 sentences. Each had only the guideline (v0.1) and the sentence text: no model, rule or LLM pre-annotation, and no access to training data, the rules or each other's files. | `work/*.raw.jsonl` |
| 2. Second pass | 2 more subagents annotated the 200 sentences in `double-annotation-ids.txt` blind. | `work/double.part*.raw.jsonl` |
| 3. Agreement | `ner_annotations.py agreement`: exact span + label match. | below |
| 4. Guideline v0.2 | The disagreements were mostly open conventions, not misreadings. They were settled as decisions D1–D22 in [03](03-ner-guideline.md#decisions-from-the-first-annotation-round-v02), following OntoNotes where it has a convention. | [03](03-ner-guideline.md) |
| 5. Review | 7 new subagents each checked every sentence of one chunk against v0.2, and decided the 20 sentences where the two passes disagreed. | `work/*.reviewed.raw.jsonl` |
| 6. Adjudication | One override: `Allah` in the set phrase `Insya Allah` → O (csui-test-130). | `annotated/batch-*.claude.final.jsonl` |

Annotators wrote entity strings, not character offsets. `ner_annotations.py resolve` turns them into offsets, skipping matches inside longer words (`10` in `110.000`).

### Agreement (200 sentences, two independent passes, guideline v0.1)

| | Both | Only first | Only second | F1 |
|---|---:|---:|---:|---:|
| **All labels** | 541 | 21 | 20 | **0.963** |
| PERSON | 85 | 2 | 1 | 0.983 |
| ORG | 116 | 3 | 4 | 0.971 |
| GPE | 108 | 4 | 4 | 0.964 |
| DATE | 74 | 4 | 0 | 0.974 |
| NORP | 12 | 2 | 6 | 0.750 |
| LOC | 8 | 4 | 1 | 0.762 |
| LAW | 3 | 0 | 2 | 0.750 |

All other labels score 0.89 or higher. The overall score is above the 0.85 target in [04](04-test-sets.md). The low labels have fewer than 20 mentions, so the per-label target doesn't apply, and their disagreements were the conventions that v0.2 settled:
- a country name after a noun, NORP or GPE (D2);
- islands that are also provinces (D11);
- budgets as LAW (D8).

Two passes by the same model agree more than two humans would. So this figure says the guideline is applied consistently. It doesn't show that the labels are right.

**The review changed 68 of 931 sentences (7%).** Most changes applied the v0.2 decisions, for example:
- `kedua` meaning "both" → CARDINAL;
- lowercase heads out of spans;
- `APBN 2008` → LAW;
- `saat ini` → O.

The rest fixed a few missed entities. After the review, the blind second pass agrees with the final version at 0.966.

## 2. The test set

| Label | Entities | Label | Entities |
|---|---:|---|---:|
| GPE | 520 | NORP | 64 |
| PERSON | 445 | FAC | 63 |
| ORG | 443 | LOC | 57 |
| DATE | 338 | PRODUCT | 51 |
| CARDINAL | 187 | QUANTITY | 51 |
| PERCENT | 137 | ORDINAL | 47 |
| MONEY | 126 | EVENT | 34 |
| WORK_OF_ART | 68 | LANGUAGE | 17 |
| | | LAW | 17 |
| | | TIME | 10 |

`corpus/ner/ner18-test.spacy` is built with the released pipeline's tokenizer (`to-spacy --tokenizer`), so gold spans fall on the pipeline's tokens. Three spans can't be represented exactly and are widened to the whole token: `Jeong Dojeon` inside the typo `Dojeondengan`, `CGI` in `Pasca-CGI`, and `Astra` in `non-Astra`. With spaCy's blank tokenizer, 12 spans would be.

## 3. Results

Raw text, all 18 labels, exact span + label match.

| Label | Gold | 0.2.0 | 0.4.1 | 0.4.1 recipe, 3 seeds | Silver dev, 0.4.1 |
|---|---:|---:|---:|---:|---:|
| **All** | 2,675 | 63.09 | **65.75** | **65.09 ± 0.58** | 80.80 |
| GPE | 520 | 66.8 | 68.6 | 68.1 ± 1.5 | 86.1 |
| PERSON | 445 | 58.2 | 65.7 | 65.1 ± 1.7 | 79.8 |
| ORG | 443 | 55.0 | 56.4 | 55.9 ± 0.5 | 72.3 |
| DATE | 338 | 75.4 | 75.2 | 74.7 ± 0.6 | 93.0 |
| CARDINAL | 187 | 72.4 | 75.7 | 75.8 ± 1.3 | 91.2 |
| PERCENT | 137 | 91.9 | 91.9 | 91.7 ± 0.2 | 98.0 |
| MONEY | 126 | 74.3 | 81.7 | 79.5 ± 6.2 | 91.9 |
| WORK_OF_ART | 68 | 14.6 | 16.9 | 16.3 ± 0.6 | 55.3 |
| NORP | 64 | 41.9 | 34.1 | 34.6 ± 2.8 | 87.5 |
| FAC | 63 | 41.8 | 46.9 | 42.6 ± 4.3 | 75.3 |
| LOC | 57 | 48.3 | 49.4 | 49.4 ± 3.0 | 81.3 |
| PRODUCT | 51 | 21.4 | 22.2 | 18.9 ± 2.9 | 49.8 |
| QUANTITY | 51 | 57.5 | 57.1 | 58.9 ± 1.6 | 94.9 |
| ORDINAL | 47 | 77.7 | 78.3 | 78.3 ± 0.0 | 91.5 |
| EVENT | 34 | 23.7 | 21.9 | 24.4 ± 2.2 | 39.6 |
| LANGUAGE | 17 | 0.0 | 36.4 | 31.8 ± 9.4 | 100.0 |
| LAW | 17 | 20.0 | 19.0 | 19.7 ± 0.5 | 100.0 |
| TIME | 10 | 47.1 | 44.4 | 45.3 ± 1.5 | 96.3 |

0.3.0, 0.4.0 and 0.4.1 share the NER model, so they score the same (65.75). The 3-seed column uses the 0.4.1 recipe's seeds 0–2 ([`metrics/ner18-test/`](../metrics/ner18-test/)). Labels with fewer than ~50 mentions move by several points from one seed to the next.

### What it shows

- **The silver dev set was far too optimistic: 80.8 there, 65.1 here.** It was labelled by the same LLM + rule process as the training data, so it rewards the model for copying that process. The gap is largest for the labels that come only from LLM and rule labels: LAW and LANGUAGE (100 → ~20–35), NORP (88 → 35), WORK_OF_ART (55 → 16) and QUANTITY (95 → 59). The silver dev scores in the model card must be read with this in mind.
- **ORG (56) and PERSON (65) are much lower than on the older 3-label test sets** (NER UI 83, NER UGM 76). The NER-18 text is mostly Wikipedia (GSD) and economic news (CSUI). It has many foreign names, organisations and works, and labels the older sets don't have, which take mentions away from PERSON/ORG/GPE.
- **Numbers and dates are the strongest group** (PERCENT 92, MONEY 80, ORDINAL 78, CARDINAL 76, DATE 75), helped by the rule component.
- **0.2.0 → 0.4.1: +2.7 F overall**, from pretraining and the rule fix. PERSON +7.5 and MONEY +7.4 are the biggest gains, and NORP −7.8 the biggest loss. Single-run gains are within the seed spread for small labels.

## 4. Caveats

- **Same model family as some training labels' authors.** The training data for the new labels comes from a local LLM (via Ollama), not the LLM that annotated the test set. But that same LLM wrote this project's guideline, rules and merge scripts in earlier sessions. Annotator and rules may therefore share conventions, which could make the rule-backed labels (dates, numbers) look better than they would against human gold.
- **No human has checked it.** A human review of a sample, for example the 200 double-annotation sentences, would show how far the LLM's labels are from human labels.
- **Batch 3 (PUD) is not annotated.**

## Files

- `annotation/ner-test/annotated/batch-1-gsd-test.claude.final.jsonl`, `batch-2-csui-test.claude.final.jsonl`: the final annotations, in the project format, with `note` fields on unsure cases.
- `annotation/ner-test/annotated/claude/work/`: every pass (`raw` = entity strings, `resolved`/`final` = offsets), the second-annotator alternatives (`alt`), and `passA.jsonl` / `passB.jsonl` for the agreement figure.
- `corpus/ner/ner18-test.spacy`: built by `weasel run ner18-test`, which also scores the release.

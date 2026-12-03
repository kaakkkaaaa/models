# 13 · NER-18 test batch 3 (PUD), rules aligned with guideline v0.2, and a human-check packet

Three follow-ups to [12](12-ner18-claude-data.md):
1. The remaining NER-18 test batch is annotated.
2. The rule component's date and number spans now follow guideline v0.2.
3. A sample is prepared so a human can check the LLM-annotated test set.

## 1. NER-18 test, batch 3: UD Indonesian-PUD

**1,000 sentences and 1,976 entities**, annotated by an LLM and not human-verified (`annotation/ner-test/annotated/batch-3-pud-test.claude.final.jsonl`). The protocol was that of batches 1–2 ([11](11-ner18-test.md)), minus the agreement round, which was already measured at 0.963:
- 7 independent first passes with guideline v0.2;
- 7 reviewers who checked every sentence.

The reviewers changed 7 sentences. Most often, a country after `tentara` meaning soldiers became NORP under D2.

PUD is news and Wikipedia text translated from English, so it has many foreign names: PERSON 418, GPE 392, DATE 305, ORG 164, LOC 153, CARDINAL 149, NORP 102, WORK_OF_ART 54, EVENT 42, ORDINAL 41, PRODUCT 32, MONEY 29, FAC 29, PERCENT 22, LANGUAGE 15, TIME 11, QUANTITY 9, LAW 9.

It is kept as a separate test file (`corpus/ner/ner18-test-pud.spacy`, `weasel run ner18-test-pud`), so the batch 1–2 numbers stay comparable with earlier reports.

| 3-seed means, all 18 labels | NER-18 batches 1–2 | **NER-18 PUD** |
|---|---:|---:|
| 0.4.1 recipe | 65.09 | 61.21 |
| 0.5.0 recipe | 73.13 | 65.47 |
| 0.6.0 recipe | 75.89 | **70.37** |

The gains from the LLM-annotated training data carry over to translated text: +9.2 from 0.4.1 to 0.6.0 on PUD. PUD scores lower overall, as the UD parsing scores do. The text is a different domain, and it has more foreign names and fewer number and date expressions.

## 2. Rules aligned with guideline v0.2

The rule component (`scripts/id_rules.py`) built some date and number spans differently from guideline v0.2. It now has a `conventions` setting. `"v0.1"` is the default and keeps the behaviour of releases up to 0.6.0; `"v0.2"` applies:
- **D1:** an approximator or bound before a number is inside the span: `sekitar Rp 9.000`, `lebih dari 20 persen`, `minus 1,2 persen`, `setidaknya 300 ton`. Not for DATE and TIME, where `hingga` means "until".
- **D14:** `lalu` / `mendatang` / `silam` after a full date are inside the span (`14 Maret 2007 lalu`). Two DATE spans joined by `hingga` / `sampai` / `-` / `–` become one range.
- **D15:** a weekday followed by a time of day (`Selasa pagi`) is TIME.

The rules never override names or longer model spans, so these changes only affect spans the rules add or extend. `scripts/test_rules.py` has 9 new v0.2 cases, and all 51 pass with the UD tokenizer.

**Chosen on the dev sets only** (0.6.0 recipe, 3 seeds; `evaluate_ner.py --rules-conventions`):

| | Seeds 0 / 1 / 2 | Mean |
|---|---|---:|
| LLM-annotated dev, rules v0.1 | 72.55 / 72.35 / 73.36 | 72.75 |
| LLM-annotated dev, **rules v0.2** | 73.60 / 73.57 / 74.07 | **73.75** |
| Human NER dev splits (PERSON/ORG/PLACE) | identical for v0.1 and v0.2 | |

The human dev splits are unchanged because they score names only. **Frozen tests** were scored once, after the choice:

| 3-seed means | NER-18 batches 1–2 | NER-18 PUD |
|---|---:|---:|
| 0.6.0 recipe, rules v0.1 | 75.89 | 70.37 |
| 0.6.0 recipe, **rules v0.2** | **76.80** | **71.31** |

About +1 F on both, from aligning span conventions alone, with every seed improving. The old NER training data still carries v0.1 rule labels (from `build-ner18`). Rebuilding it with v0.2 and retraining is the natural next step.

`assemble.py --rules-conventions v0.2` builds a pipeline with the new conventions.

**Released as 0.6.1** (`weasel run assemble-0.6.1`, `package`, `push-hf`): the 0.6.0 models with rules v0.2. Its scores match the seed-0 run exactly ([`metrics/v0.6.1/`](../metrics/v0.6.1/)):
- NER-18 batches 1–2: 76.67 (0.6.0: 75.50);
- NER-18 PUD: 70.56 (0.6.0: 69.69);
- LLM-annotated dev: 73.60 (0.6.0: 72.55).

The human-annotated 3-label test sets and the UD scores are identical to 0.6.0.

## 3. Human-check packet

The LLM-annotated test sets have not been checked by a human, and [12 §6](12-ner18-claude-data.md#6-second-batch-and-release-060) showed how an LLM-only evaluation can mislead. `annotation/ner-test/human-check/` holds a 100-sentence sample (277 LLM-annotated entities) from the 200 double-annotation sentences of batches 1–2:
- an empty file for blind annotation in Doccano or Label Studio;
- a pre-filled file for a faster review;
- The LLM's labels, for the comparison.

The README there explains both options and the `ner_annotations.py agreement` command. Blind annotation takes about 20–30 minutes. The check is optional. LLM annotation is acceptable for this research model, as long as the 18-label scores keep the "LLM-annotated, not human-verified" label. The packet is there for anyone who wants to cite those scores as human-level accuracy.

## 4. Retraining on v0.2 rule labels (not released)

The older NER training sets (NERGRIT, NER UI, NER UGM, NERP) get their date and number labels from the rules (`build-ner18`). Rebuilt with rules v0.2 (`weasel run build-ner18-v02`, into `corpus/ner18-v02/`), about 580 rule spans in 476 of 11,249 sentences changed. The gold names and the LLM labels are untouched.

The 0.6.x NER recipe was retrained on this data (3 seeds) and assembled with rules v0.2 (`seeds-ner18-v02`):

| 3-seed means | LLM-annotated dev | Human dev splits: NERGRIT / NER UI / NER UGM / NERP (average) |
|---|---:|---|
| 0.6.1 recipe (v0.1 rule labels in training, v0.2 rules at runtime) | 73.74 | 70.87 / 86.11 / 74.65 / 74.11 (76.43) |
| v0.2 rule labels in training | 73.83 | 71.44 / 85.77 / 75.01 / 74.47 (76.67) |

- **No meaningful gain:** +0.09 on the LLM-annotated dev set and +0.24 on the human average, well within the seed spread.
- **Why:** the NER model alone did learn the new boundaries (+0.6 on the LLM-annotated dev set). But in the full pipeline the v0.2 rules already fix the same date and number spans at runtime.
- **Decision:** no new release, so the test sets were not scored for this. Future NER training uses `corpus/ner18-v02` by default, so that training labels and runtime rules follow the same conventions. `corpus/ner18` stays as it is, so 0.3.0–0.6.1 remain reproducible.

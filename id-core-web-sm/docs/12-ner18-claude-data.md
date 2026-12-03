# 12 · LLM-annotated dev and training data for 18-label NER (0.5.0, 0.6.0)

The NER-18 test set ([11](11-ner18-test.md)) put 0.4.1 at 65 F. The silver dev set had said 81. Two causes were likely:
- **No reliable dev set.** The silver dev set was labelled by the same LLM + rule process as the training data, so it rewarded copying that process.
- **Thin, noisy training labels for 15 of the 18 labels.** The old training data has gold PERSON/ORG/place spans only. Everything else came from rules and a local LLM, and every token nothing labelled was marked "not an entity". So a missed book title, law or nationality was a negative example.

This round fixes both with LLM-annotated data, and tests one more idea:
1. **A dev set** annotated like the test set.
2. **2,000 training sentences** with all 18 labels.
3. **"Unknown" instead of "not an entity"** for capitalised, unlabelled tokens in the old data.

**Result: 0.5.0 scores 72.67 F on the NER-18 test set (3 seeds of the recipe: 73.13 ± 0.58), up from 65.09. A second batch (§6) brought 0.6.0 to 75.50 (recipe: 75.89 ± 0.50).** The human-annotated 3-label test sets hold or improve. Step 3 didn't help and isn't used.

## 1. Data

All text is from the UD Indonesian-GSD and -CSUI training and dev splits, licensed CC BY-SA 4.0. It is the same domain as the NER-18 test set, and the UD splits don't overlap it. News treebanks repeat stories across splits, so [`export_ner_claude_batches.py`](../scripts/export_ner_claude_batches.py) drops every sentence that shares a run of 5 words with any UD test sentence (GSD, CSUI or PUD). That removed 19 of 559 GSD dev, 85 of 656 CSUI train and 145 of 4,482 GSD train sentences.

| Set | Sentences | Entities | Annotation |
|---|---:|---:|---|
| **Dev** (`annotation/ner-claude/dev/ner18-dev.claude.final.jsonl`) | 740: GSD dev 540, CSUI train 200 held out from NER training | 2,100 | First pass (5 subagents), then a reviewer for every sentence |
| **Training** (`annotation/ner-claude/train/ud-train.claude.jsonl`) | 2,000: CSUI train 371, GSD train 1,629 | 5,357 | One pass with a self-review (14 subagents) |

Both followed guideline v0.2 ([03](03-ner-guideline.md)), with the same isolation as the test set: no model output, rules, training data or test annotations. The reviewers changed only 8 of 740 dev sentences, because the first pass already had the v0.2 decisions.

Every dev label has at least 11 mentions: PERSON 400, GPE 365, ORG 303, DATE 244, CARDINAL 143, NORP 92, PERCENT 91, PRODUCT 66, LOC 59, MONEY 59, WORK_OF_ART 57, FAC 48, ORDINAL 45, QUANTITY 40, EVENT 38, LAW 20, LANGUAGE 19, TIME 11.

## 2. Variants (dev set, 3 seeds)

All NER models start from the pretrained tok2vec and choose checkpoints on the new dev set. Each is assembled with the 0.4.1 UD model of the same seed and scored as a full pipeline, with the rule component.

| Variant | Dev F, seeds 0 / 1 / 2 | Mean |
|---|---|---:|
| 0.4.1 recipe (checkpoints chosen on the silver dev set) | 60.27 / 59.81 / 59.75 | 59.94 |
| Old data, checkpoints on the new dev set (`old`) | 61.41 / 61.15 / 60.91 | 61.16 |
| **Old data + LLM-annotated training text** (`claude`) | 67.88 / 67.92 / 68.43 | **68.08** |
| `claude` + capitalised unlabelled tokens in the old data marked "unknown" | 67.43 / 67.26 / 66.54 | 67.08 |
| The same, with the LLM-annotated text repeated 3 times | 67.66 / 68.32 / 67.49 | 67.82 |

- **Choosing checkpoints on a real dev set** is worth +1.2 on its own.
- **The LLM-annotated training text** adds +6.9 on top of that. Every label gains, the rare ones most: WORK_OF_ART +24.8, LAW +17.8, TIME +12.3, NORP +10.1.
- **The "unknown" marking costs 1 point** ([`ner_uncovered_missing.py`](../scripts/ner_uncovered_missing.py), with 19,312 old-data tokens changed). Recall rises (66.5 → 68.5) but precision falls more (69.7 → 65.7). The model loses the old data's evidence for what isn't a name, such as titles like `Presiden`. Repeating the LLM-annotated text 3 times only wins the point back. Not adopted.

## 3. Frozen test sets (3 seeds)

Only the chosen variant (`claude`) and its baseline (`old`) were scored on the test sets ([`metrics/seeds/summary-ner18c.md`](../metrics/seeds/summary-ner18c.md)).

| Test set | 0.4.1 recipe | `old` | **`claude` (0.5.0 recipe)** |
|---|---:|---:|---:|
| **NER-18 test, 18 labels (LLM-annotated)** | 65.09 ± 0.58 | 66.07 ± 0.24 | **73.13 ± 0.58** |
| NERGRIT (PERSON/ORG/PLACE, human) | 65.38 ± 1.85 | 63.81 ± 1.35 | 66.47 ± 0.49 |
| NER UI | 83.18 ± 0.24 | 84.03 ± 0.44 | 84.91 ± 0.90 |
| NER UGM | 76.55 ± 0.27 | 76.90 ± 1.05 | 76.68 ± 0.48 |
| Luthfi Wikipedia gold | 69.32 ± 0.45 | 69.53 ± 1.02 | 70.93 ± 0.87 |
| NERP (truecased) | 73.56 ± 0.90 | 73.78 ± 0.41 | 73.39 ± 1.10 |

**The gain holds on human-annotated data.** The dev set, the test set and the new training data were all annotated by an LLM, so part of the NER-18 gain could be the model learning the LLM's conventions. The five older test sets were annotated by humans, and they hold or improve: NERGRIT +1.1, NER UI +1.7 and Luthfi +1.6, with NER UGM and NERP level within the seed spread. So the new data teaches real names, not only conventions.

NER-18 by label, 0.4.1 recipe → 0.5.0 recipe (3-seed means):
- **Largest gains:** LANGUAGE 32 → 63, LAW 20 → 41, PRODUCT 19 → 32, WORK_OF_ART 16 → 31, NORP 35 → 48, ORG 56 → 66, LOC 49 → 56, GPE 68 → 77, PERSON 65 → 74, QUANTITY 59 → 69, ORDINAL 78 → 87.
- **EVENT didn't improve:** 24 for the 0.4.1 recipe, 31 for `old`, 26 for `claude`. With 34 mentions this is within the noise.

UD scores are unchanged: it's the same UD model.

## 4. Release 0.5.0

**0.5.0** = the 0.4.1 UD model + the seed-0 `claude` NER model + the lemma fallback (`weasel run assemble-0.5.0`, `package`, `push-hf`). Its scores match the seed-0 run exactly ([`metrics/v0.5.0/`](../metrics/v0.5.0/)):

| Test set | 0.4.1 | 0.5.0 |
|---|---:|---:|
| NER-18 test, 18 labels (LLM-annotated) | 65.75 | **72.67** |
| NERGRIT | 63.25 | 66.32 |
| NER UI | 83.44 | 84.56 |
| NER UGM | 76.28 | 76.76 |
| Luthfi Wikipedia gold | 69.77 | 71.89 |
| NERP (truecased) | 72.72 | 73.96 |

The pipeline's metadata lists the LLM-annotated sentences as a source (CC BY-SA 4.0, like the UD text).

## 5. Follow-up experiments (dev set only)

Two quick checks decided how much more to annotate. Both use the full pipeline, 3 seeds, and the LLM-annotated dev set only:

| Training data | Dev F |
|---|---:|
| Old data only | 61.2 |
| Old + 1,000 LLM-annotated sentences (random half) | 64.9 |
| Old + 2,000 LLM-annotated sentences (0.5.0 recipe) | 68.1 |
| 2,000 LLM-annotated sentences only | 68.1 |
| Old data with its rule-made DATE/TIME/number labels marked "unknown" + 2,000 LLM-annotated | 68.8 |

- **The learning curve was still rising:** the first 1,000 sentences gave +3.7 and the second +3.2.
- **LLM-annotated data alone matched old + LLM-annotated data overall, but not by label.** It was much better on dates and numbers (DATE 85 vs 74): the old data's rule-made date labels follow different boundaries from guideline v0.2. It was worse on names (ORG 58 vs 62, PRODUCT 4 vs 22).
- **Marking the old rule-made labels "unknown"** improved DATE (+5.5) but cost QUANTITY, PERCENT and CARDINAL (−3 to −7), because the 2,000 LLM-annotated sentences then carry the numbers alone.

## 6. Second batch and release 0.6.0

**More data** ([`export_ner_claude_more.py`](../scripts/export_ner_claude_more.py), `weasel run export-ner18-claude-more`):

| Batch | Sentences | Entities | Notes |
|---|---:|---:|---|
| Wikipedia, picked for the weak labels | 2,000 | 8,534 | 400 sentences per cue group (`film`/`album`/`novel` → WORK_OF_ART; `merek`/`ponsel`/brand names → PRODUCT; `Piala`/`Perang`/`Festival` → EVENT; `UU`/`Perjanjian`/`Konvensi` → LAW; `Stadion`/`Bandara`/`Jalan` → FAC) |
| The remaining GSD train sentences | 2,675 | 7,144 | |

Both batches were filtered against every frozen test set, including the human NER test sets: no sentence shares a run of 5 words with one. The Luthfi gold standard is Wikipedia text, so this matters. Annotation was one pass with a self-review. The usage limit interrupted the GSD batch during its self-review; the resumed review changed 14 of 7,144 entities.

With the first batch there are now **6,675 LLM-annotated training sentences and 21,035 entities**. Rare labels gained several times over: WORK_OF_ART 1,402, EVENT 921, FAC 881, PRODUCT 816, LAW 364.

**Variants** (3 seeds, full pipeline):

| | LLM-annotated dev | Human dev splits (NERGRIT / NER UI / NER UGM / NERP) |
|---|---:|---|
| 0.5.0 recipe | 68.1 | |
| `all`: old + all LLM-annotated data | 72.8 | **70.9 / 86.1 / 74.7 / 74.1** |
| `allonly`: LLM-annotated data only | **73.6** | 63.1 / 64.0 / 59.7 / 53.6 |
| `all` with the old DATE/TIME labels "unknown" (pre-review data) | 73.1 | – |

**The LLM-annotated dev set alone picked the wrong model.** The selection rule fixed before this round was "highest score on the LLM-annotated dev set, `all` on a tie within 0.3". It picks `allonly`. But `allonly` loses 8–22 points on the human-annotated dev splits, and the same on the human test sets. Without the old data, the model loses the human datasets' conventions and domains, which an LLM-annotated dev set can't measure. Its higher score there reflects matching the annotating LLM's own conventions.

This came to light by looking at the test scores first. The human dev splits, which may be used for selection, give the same answer on their own. **From now on, model selection uses both the LLM-annotated dev set and the human NER dev splits.** `all` is the 0.6.0 recipe.

**Frozen test sets, 3 seeds** ([`metrics/seeds/summary-ner18c-all.md`](../metrics/seeds/summary-ner18c-all.md)):

| Test set | 0.5.0 recipe | **0.6.0 recipe (`all`)** | `allonly` |
|---|---:|---:|---:|
| NER-18 test, 18 labels (LLM-annotated) | 73.13 ± 0.58 | **75.89 ± 0.50** | 76.35 ± 0.94 |
| NERGRIT | 66.47 ± 0.49 | 67.43 ± 0.65 | 59.40 ± 0.87 |
| NER UI | 84.91 ± 0.90 | 84.64 ± 1.15 | 62.24 ± 0.72 |
| NER UGM | 76.68 ± 0.48 | 77.12 ± 0.96 | 62.00 ± 0.14 |
| Luthfi Wikipedia gold | 70.93 ± 0.87 | 72.34 ± 0.20 | 69.46 ± 1.00 |
| NERP (truecased) | 73.39 ± 1.10 | 73.00 ± 1.54 | 53.80 ± 0.92 |

- **NER-18 by label, 0.5.0 → 0.6.0 recipe:**
  - largest gains: EVENT 26 → 36, LANGUAGE 63 → 73, NORP 48 → 56, WORK_OF_ART 31 → 38, PERSON 74 → 79, GPE 77 → 81, LOC 56 → 59;
  - dates and numbers: DATE 82 → 84, CARDINAL 80 → 83;
  - **LAW didn't improve:** 41 → 32 ± 13 (17 mentions, so very noisy).
- **The human-annotated sets hold or improve:** NERGRIT +1.0, Luthfi +1.4, NER UGM +0.4, with NER UI and NERP level within the spread.
- UD scores are unchanged: same UD model.

**Release 0.6.0** = the 0.4.1 UD model + the seed-0 `all` NER model + the lemma fallback (`weasel run assemble-0.6.0`, `package`, `push-hf`). Its scores match the seed-0 run exactly ([`metrics/v0.6.0/`](../metrics/v0.6.0/)):

| Test set | 0.5.0 | 0.6.0 |
|---|---:|---:|
| NER-18 test, 18 labels (LLM-annotated) | 72.67 | **75.50** |
| NERGRIT | 66.32 | 68.00 |
| NER UI | 84.56 | 84.24 |
| NER UGM | 76.76 | 76.34 |
| Luthfi Wikipedia gold | 71.89 | 72.57 |
| NERP (truecased) | 73.96 | 73.97 |

## 7. Next

- **The weakest labels** on the NER-18 test (0.6.0): PRODUCT 27, WORK_OF_ART 31, EVENT 39 and LAW 42. They have 1–2 dozen test mentions each, so a larger test set (batch 3, PUD) would be needed to measure progress on them reliably.
- **Align the rule component with guideline v0.2** for dates and numbers (approximators and framing words inside the span), measured on both dev sets. Then the old data's rule labels would stop conflicting with the LLM-annotated data.
- **An optional human check** of the NER-18 test and dev sets ([11](11-ner18-test.md#4-caveats), packet in [13](13-pud-rules-human-check.md#3-human-check-packet)) would turn the LLM-annotated scores into human-checked ones. Model choices must keep using the human NER dev splits, because this round showed how an LLM-only evaluation can mislead.

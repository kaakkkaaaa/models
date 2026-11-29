# 12 · A Claude-annotated dev set and training data for 18-label NER

The NER-18 test set ([11](11-ner18-test.md)) put 0.4.1 at 65 F. The silver dev set had said 81. Two causes were likely:
- **No reliable dev set.** The silver dev set was labelled by the same LLM + rule process as the training data, so it rewarded copying that process.
- **Thin, noisy training labels for 15 of the 18 labels.** The old training data has gold PERSON/ORG/place spans only. Everything else came from rules and a local LLM, and every token nothing labelled was marked "not an entity". So a missed book title, law or nationality was a negative example.

This round fixes both with Claude-annotated data, and tests one more idea:
1. **A dev set** annotated like the test set.
2. **2,000 training sentences** with all 18 labels.
3. **"Unknown" instead of "not an entity"** for capitalised, unlabelled tokens in the old data.

**Result: 0.5.0 scores 72.67 F on the NER-18 test set (3 seeds of the recipe: 73.13 ± 0.58), up from 65.09.** The human-annotated 3-label test sets hold or improve. Step 3 didn't help and isn't used.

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
| **Old data + Claude training text** (`claude`) | 67.88 / 67.92 / 68.43 | **68.08** |
| `claude` + capitalised unlabelled tokens in the old data marked "unknown" | 67.43 / 67.26 / 66.54 | 67.08 |
| The same, with the Claude text repeated 3 times | 67.66 / 68.32 / 67.49 | 67.82 |

- **Choosing checkpoints on a real dev set** is worth +1.2 on its own.
- **The Claude training text** adds +6.9 on top of that. Every label gains, the rare ones most: WORK_OF_ART +24.8, LAW +17.8, TIME +12.3, NORP +10.1.
- **The "unknown" marking costs 1 point** ([`ner_uncovered_missing.py`](../scripts/ner_uncovered_missing.py), with 19,312 old-data tokens changed). Recall rises (66.5 → 68.5) but precision falls more (69.7 → 65.7). The model loses the old data's evidence for what isn't a name, such as titles like `Presiden`. Repeating the Claude text 3 times only wins the point back. Not adopted.

## 3. Frozen test sets (3 seeds)

Only the chosen variant (`claude`) and its baseline (`old`) were scored on the test sets ([`metrics/seeds/summary-ner18c.md`](../metrics/seeds/summary-ner18c.md)).

| Test set | 0.4.1 recipe | `old` | **`claude` (0.5.0 recipe)** |
|---|---:|---:|---:|
| **NER-18 test, 18 labels (Claude-annotated)** | 65.09 ± 0.58 | 66.07 ± 0.24 | **73.13 ± 0.58** |
| NERGRIT (PERSON/ORG/PLACE, human) | 65.38 ± 1.85 | 63.81 ± 1.35 | 66.47 ± 0.49 |
| NER UI | 83.18 ± 0.24 | 84.03 ± 0.44 | 84.91 ± 0.90 |
| NER UGM | 76.55 ± 0.27 | 76.90 ± 1.05 | 76.68 ± 0.48 |
| Luthfi Wikipedia gold | 69.32 ± 0.45 | 69.53 ± 1.02 | 70.93 ± 0.87 |
| NERP (truecased) | 73.56 ± 0.90 | 73.78 ± 0.41 | 73.39 ± 1.10 |

**The gain holds on human-annotated data.** The dev set, the test set and the new training data were all annotated by Claude, so part of the NER-18 gain could be the model learning Claude's conventions. The five older test sets were annotated by humans, and they hold or improve: NERGRIT +1.1, NER UI +1.7 and Luthfi +1.6, with NER UGM and NERP level within the seed spread. So the new data teaches real names, not only conventions.

NER-18 by label, 0.4.1 recipe → 0.5.0 recipe (3-seed means):
- **Largest gains:** LANGUAGE 32 → 63, LAW 20 → 41, PRODUCT 19 → 32, WORK_OF_ART 16 → 31, NORP 35 → 48, ORG 56 → 66, LOC 49 → 56, GPE 68 → 77, PERSON 65 → 74, QUANTITY 59 → 69, ORDINAL 78 → 87.
- **EVENT didn't improve:** 24 for the 0.4.1 recipe, 31 for `old`, 26 for `claude`. With 34 mentions this is within the noise.

UD scores are unchanged: it's the same UD model.

## 4. Release 0.5.0

**0.5.0** = the 0.4.1 UD model + the seed-0 `claude` NER model + the lemma fallback (`weasel run assemble-0.5.0`, `package`, `push-hf`). Its scores match the seed-0 run exactly ([`metrics/v0.5.0/`](../metrics/v0.5.0/)):

| Test set | 0.4.1 | 0.5.0 |
|---|---:|---:|
| NER-18 test, 18 labels (Claude-annotated) | 65.75 | **72.67** |
| NERGRIT | 63.25 | 66.32 |
| NER UI | 83.44 | 84.56 |
| NER UGM | 76.28 | 76.76 |
| Luthfi Wikipedia gold | 69.77 | 71.89 |
| NERP (truecased) | 72.72 | 73.96 |

The pipeline's metadata lists the Claude-annotated sentences as a source (CC BY-SA 4.0, like the UD text).

## 5. Next

- **More of the same data.** The remaining ~2,800 leak-filtered GSD train sentences are the obvious next batch. Two cheap checks should come first:
  - a learning curve: does 1,000 Claude sentences give most of the gain?
  - training on the Claude text alone: does the old data still help?
- **Targeted Wikipedia sentences for the weak labels:** EVENT (26), PRODUCT (28), WORK_OF_ART (34) and LAW (35) on the NER-18 test, picked by cue words such as `film`, `album`, `UU`, `Piala`, `Stadion` and brand names. They must be filtered against the Luthfi Wikipedia test set as well as UD.
- **A human check** of the NER-18 test and dev sets ([11](11-ner18-test.md#4-caveats)) is still the main open question about all of these numbers.

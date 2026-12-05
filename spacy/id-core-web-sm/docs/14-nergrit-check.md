# 14 · Why NERGRIT scores low: a conventions check

NERGRIT is the lowest of the five human-annotated NER test sets: 68.0 F for 0.6.1, against 72–84 for the others. If the gap came from NERGRIT labelling things differently from our guideline, it would be partly a scoring artefact. This checks that on NERGRIT's **dev split** only; the test split was not looked at.

## 1. Errors on NERGRIT dev (0.6.1, PERSON/ORG/PLACE)

662 gold entities: 467 right, 195 missed and 186 extra or wrong (381 errors).

| Error type | Count |
|---|---:|
| Missed PLACE / ORG / PERSON | 45 / 27 / 20 |
| Extra PLACE / ORG / PERSON | 30 / 29 / 26 |
| Boundary only | 39 |
| Wrong label (PLACE→ORG 20, ORG→PERSON 11, PLACE→PERSON 8, PERSON→ORG 7, other 8) | 54 |
| Boundary and label | 10 |

## 2. Convention differences: 35 of 381 errors (9%)

- **Schools and universities.** NERGRIT is inconsistent with itself: its training split labels `SMA Negeri 4 Yogyakarta`, `Universitas Cleveland` and the like PLACE 124 times and ORG 112 times. NER UI and NER UGM use ORG (15 and 4 spans), as does our guideline. This causes 25 dev errors, and any model loses about half of them whichever label it picks.
- **Lowercase generic heads.** NERGRIT keeps the head inside 150 place spans (`kecamatan Gajahmungkur kota Semarang`, about 5% of its places). Our guideline (D6) and NER UI / NER UGM (1 and 8 spans) leave it out. This causes 10 dev errors.
- **Titles.** These are rare (21 spans) and inconsistent: `Sir Andrew Aguecheek` keeps the title, `Komodor Udara Suryadi Suryadarma` drops it.

## 3. The rest: gold noise and real model errors

**Noise in NERGRIT's gold labels** is common in the error samples. It was not counted exactly. Examples:
- `Kecamatan` alone labelled PLACE;
- `Prefektur Yamagata modern` labelled PERSON;
- `Hamilton` labelled PLACE inside `Lewis Hamilton`;
- `Kosgoro` (an organisation) labelled PLACE;
- `Minangkabau` in `ulama Minangkabau` labelled PLACE, where it is an ethnic group.

**Real model errors:**
- missed foreign names (`Joel Silver`, `Tyra Banks`, `Izumi Sakai`) and organisations (`Twitter`, `Baby VOX`, `Kementerian Perhubungan`, `CW`);
- bands, companies and media tagged PERSON (`Library Journal`, `Black Skin`, `Lotte`, `James Last Orchestra`);
- titles of works tagged PERSON (`Prison Break`, `Stealth`), where they are WORK_OF_ART;
- spans running into the next lowercase word (`Eun - Hye bersolo`, `klip Samsons`, `andil George`);
- ethnic groups tagged as places (`Sunda`, `jawa`, `aceh`), where they are NORP.

## 4. What follows

- **NERGRIT's score is mostly not a convention artefact.** Only 9% of the errors are conventions. But its internal inconsistency and gold noise cap what any guideline-consistent model can score, probably in the low 70s.
- **Normalising NERGRIT's training labels.** NERGRIT train is part of our NER training data. [`normalize_nergrit.py`](../scripts/normalize_nergrit.py) moves its labels to the guideline: schools to ORG, lowercase heads out of place spans.
  - In the `build-ner18` output, the PLACE-labelled schools are already missing (unknown), because `split_place` could not type them. So only the lowercase heads change: 134 spans.
  - The effect is measured in §5.
- **The real errors point the next annotation batch** at music, entertainment and company text (bands, labels, media, TV series, foreign names) as well as PRODUCT ([`export_ner_claude_more.py --batch3`](../scripts/export_ner_claude_more.py)).

## 5. Result: normalising NERGRIT's training labels (not adopted)

The 0.6.x NER recipe on the v0.2 old data (`build-ner18-v02`) was retrained with NERGRIT train normalised: 134 lowercase heads removed from place spans. 3 seeds, full pipeline with rules v0.2. The run names in `metrics/ner18-dev/` are `pipe-callf02nn`.

| 3-seed means | LLM-annotated dev | Human dev: NERGRIT / NER UI / NER UGM / NERP (average) |
|---|---:|---|
| v0.2 old data | 73.83 | 71.44 / 85.77 / 75.01 / 74.47 (76.67) |
| v0.2 old data, NERGRIT normalised | 73.89 | 69.39 / 86.24 / 75.22 / 73.99 (76.21) |

No gain on the LLM-annotated dev set, and a loss on the human average, mostly on NERGRIT dev itself. That loss is partly by construction: NERGRIT dev still keeps the lowercase heads. **Not adopted**: NERGRIT train stays as it is. [`normalize_nergrit.py`](../scripts/normalize_nergrit.py) is kept for reference.

## 6. A third LLM-annotated batch aimed at the real errors (not released)

**Data** (`weasel run export-ner18-claude-batch3`): 2,000 Wikipedia sentences picked by cue words. They are weighted towards PRODUCT (600) and towards music, entertainment and company text (400), where the check above found real ORG/PERSON/WORK_OF_ART errors, plus WORK_OF_ART (400), EVENT (300) and LAW (300).
- Filtered against every frozen test set and every earlier batch.
- Annotated by an LLM in one pass with a self-review, like the other training batches.
- Result: 8,698 entities (PRODUCT 862, ORG 1,454, WORK_OF_ART 1,043, EVENT 498, LAW 266), in `annotation/ner-claude/train3/wiki-targeted2.claude.jsonl`. One `Insya Allah` was set to O, as in the test sets.

With it there are 8,675 LLM-annotated training sentences.

**Dev sets** (3 seeds, NER trained on `build-ner18-v02` old data plus all LLM-annotated batches, rules v0.2):

| 3-seed means | LLM-annotated dev | Human dev average (per seed) |
|---|---:|---|
| 0.6.1 recipe | 73.74 | 76.43 (76.79 / 76.59 / 75.91) |
| v0.2 old data | 73.83 | 76.67 (76.99 / 76.46 / 76.57) |
| v0.2 old data + batch 3 | **74.48** | 76.06 (76.51 / 75.61 / 76.07) |

On the LLM-annotated dev set, the gain came from the targeted labels: PRODUCT 35.8 → 49.3, WORK_OF_ART 38.8 → 42.5, FAC 43.3 → 46.4. The human average was about one standard deviation lower. It was adopted on these numbers.

**Frozen tests** (3 seeds; [`metrics/seeds/summary-ner18c-batch3.md`](../metrics/seeds/summary-ner18c-batch3.md), `metrics/ner18-test-pud/`):

| Test set | 0.6.1 recipe | With batch 3 |
|---|---:|---:|
| NER-18 batches 1–2 (LLM-annotated) | 76.81 ± 0.12 | 76.69 ± 0.57 |
| NER-18 PUD (LLM-annotated) | 71.31 ± 0.67 | 72.30 ± 0.28 |
| NERGRIT / NER UI / NER UGM / Luthfi / NERP (human) | 67.43 / 84.64 / 77.12 / 72.34 / 73.00 | 67.25 / 84.82 / 75.84 / 72.81 / 72.30 |

NER-18 by label:
- EVENT 36 → 43, LAW 32 → 46, FAC 50 → 53, LANGUAGE 73 → 81;
- PRODUCT only 32.5 → 33.8;
- PERSON 78.8 → 78.1.

**The PRODUCT gain on the dev set did not carry over to the test set.** Overall the batch is a lateral move: flat on the main 18-label test, +1.0 on translated text, and mixed on the human sets (NER UGM −1.3). **Not released**: 0.6.1 stays the current version.

The data is kept for later rounds. A likely next step is to combine it with more weight on the old human-annotated data, so the human sets don't lose ground. `weasel run seeds-ner18-batch3` reruns the comparison.

## 7. More weight on the older human-annotated data (not adopted)

Batch 3 lost a little on the human sets, so the four older training sets (`build-ner18-v02`) were repeated 2× or 3× next to all 8,675 LLM-annotated sentences. 3 seeds, full pipeline with rules v0.2:

| 3-seed means | LLM-annotated dev | Human dev average | Human dev: NERGRIT / NER UI / NER UGM / NERP |
|---|---:|---:|---|
| 0.6.1 recipe | 73.74 | 76.43 | 70.87 / 86.11 / 74.65 / 74.11 |
| Old data ×1 + all LLM-annotated | **74.48** | 76.06 | 70.66 / 85.79 / 73.95 / 73.85 |
| Old data ×2 + all LLM-annotated | 72.82 | **77.23** | 71.86 / 86.28 / 75.29 / 75.49 |
| Old data ×3 + all LLM-annotated | 71.49 | 76.46 | 69.68 / 86.19 / 75.02 / 74.96 |

**The two dev sets pull in opposite directions.** More old data improves the human-convention scores (×2: every human split up, +0.8 on average) and costs the LLM-annotated dev set (×2: −0.9, mainly PRODUCT 49.3 → 38.1). ×3 is worse on both than ×2. Interpolating, a weight near ×1.3 would land roughly level with 0.6.1 on both.

No variant beats 0.6.1 on both dev sets, so none was adopted and the test sets were not scored. With this data, NER has reached a plateau where each change trades one annotation style against the other. The next lever is model capacity (word vectors) rather than the data mix.

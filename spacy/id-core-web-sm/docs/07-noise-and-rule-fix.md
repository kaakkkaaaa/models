# 07 · Run-to-run noise and the rule tokenization fix

Two follow-ups to Phase 2. Neither changes the published model.
- **Seeds:** every model was retrained with 3 random seeds, to measure how much scores move between training runs.
- **Rule fix:** the [known issue](06-phase-2.md#7-known-issue-rules-ran-on-source-tokens-when-building-training-data) in the NER data build is fixed.

All scores are on the frozen test sets, in %, as mean ± standard deviation over seeds 0, 1 and 2 ([`metrics/seeds/summary.md`](../metrics/seeds/summary.md)).

## 1. Run-to-run noise

Each seed's pipeline was assembled from that seed's UD and NER models, as in the published one. Seed 0 is the published 0.2.0 model rebuilt, and it reproduces the published scores exactly.

| | Typical standard deviation | Smallest difference worth trusting (≈ 2 sd) |
|---|---|---|
| UPOS, Feats, Lemma | 0.02–0.3 | ~0.5 |
| UAS, LAS | 0.02–0.3 | ~0.5 |
| Sentence F | 0.6–2.1 (GSD 2.1) | ~3–4 |
| NER F per frozen test set | 0.3–1.5 (NERGRIT 1.1–1.5) | ~2 |
| Silver dev, frequent labels | 0.1–0.8 | ~1.5 |
| Silver dev, rare labels (LAW, LANGUAGE, FAC, LOC, EVENT) | 1.6–19 | not measurable |

What this means for earlier reports:
- **Phase 2's sentence F changes from IDN data (−0.74 on average, −0.94 on GSD) are within noise.** The −3.6 to −3.9 from silver trees is about twice the GSD standard deviation, so that verdict stands, but only just.
- **Phase 1 → Phase 2 NER differences of 1–2 points were within noise.** One example is NERGRIT going from 62.67 to 64.71; the 3-seed mean of the 0.2.0 recipe is 64.13 ± 1.52.
- The UPOS and LAS gains from IDN data (+0.8 and +1.9 on average) are well above the noise.
- Rare silver-dev labels have so few examples that their scores swing by 5–20 points between seeds; they can't be compared at all.

From here on, model comparisons are made over 3 seeds (`weasel run seeds`).

## 2. Rule tokenization fix

`merge-v2` (in [`llm_ner.py`](../scripts/llm_ner.py)) now runs the rules on the pipeline's own tokenization of each sentence, as at runtime, and maps the spans back to the source tokens by character offset (`build-ner18 --lexicon`).

- **Changed sentences:** 722 of 12,611 (train + silver dev).
- **Typical change:** `Senin` becomes `Senin (2/5/2016)`. Altogether 630 DATE spans were replaced by 660.
- **Other gains:** 39 MONEY spans such as `$112 juta`, previously a bare CARDINAL `juta`, and 17 QUANTITY spans.
- **Skipped:** 543 rule spans don't start or end on a source token boundary, so they're left out. Most of these are right to skip:
  - `satu` inside NERP's single token `salah satu`;
  - `kedua` inside `keduanya`;
  - digits inside `2016/07/04`.

  A few real dates are lost where the source glued a full stop onto the bracket (`(18/10).`).

While checking the output, one more rule bug turned up and was fixed. The standalone dateline rule (`(22/3)`, `(10/2/2017)`) included the brackets in the DATE entity. They are now matched but trimmed, as OntoNotes does. `Senin (24/8/2014)` keeps its brackets because they're inside the span. There is a new test case: 42 of 42 rule tests pass.

| Frozen test set (PERSON/ORG/PLACE) | 0.2.0 data | Fixed data | Difference |
|---|---:|---:|---:|
| NERGRIT | 64.13 ± 1.52 | 64.08 ± 1.12 | −0.05 |
| NER UI | 83.96 ± 0.70 | 84.39 ± 0.67 | +0.43 |
| NER UGM | 74.69 ± 0.60 | 75.75 ± 0.99 | +1.06 |
| Luthfi Wikipedia gold | 67.08 ± 0.95 | 67.62 ± 0.57 | +0.54 |
| NERP (truecased) | 72.34 ± 0.34 | 72.20 ± 0.67 | −0.14 |

On the corrected silver dev set, overall F is 80.55 ± 0.26 with the 0.2.0 data and 80.37 ± 0.14 with the fixed data. DATE is 93.11 vs 93.00. The UD scores are unchanged, since the UD models are the same.

**Verdict: the fix is correct but makes no measurable difference.** All differences are within about one standard deviation. That fits the cause: since 0.2.0 the pipeline's rule component already replaces split dates at runtime. The NER model therefore never had to get these dates right on its own, and better training labels for them change little. The fixed data is now the default in `build-ner18`. It will go into the next release together with a change that does improve scores, rather than as a release of its own.

The silver dev set itself changed with the fix. The published model scores 80.72 on it, against 79.3 on the old version. Silver-dev scores from before and after this change can't be compared.

## Note: keep training output out of iCloud

`~/Documents` syncs to iCloud Drive on this machine. iCloud made conflict copies (`ner 2`, `tokenizer 3`) inside checkpoint folders while spaCy was rewriting them, and two training runs crashed with `FileNotFoundError`. `training/` is now a symlink to `training.nosync/`, a folder iCloud skips. Both are gitignored. If you clone the repo into a synced folder, do the same before training:

```bash
mkdir training.nosync && ln -s training.nosync training
```

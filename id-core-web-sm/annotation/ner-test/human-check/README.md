# Human check of the Claude-annotated NER-18 test set

The NER-18 test set ([docs/11](../../../docs/11-ner18-test.md)) was annotated by Claude, not by humans. This folder holds a **100-sentence sample** for a human check. The sentences are drawn at random (seed 0) from the 200 double-annotation sentences of batches 1–2. The check measures how far Claude's labels are from a human's. **It is optional:** Claude annotation is acceptable for this research model, and the 18-label scores are reported as "Claude-annotated, not human-verified". Do the check only if you want to cite those scores as human-level accuracy.

| File | Contents |
|---|---|
| `sample-blank.jsonl` | The 100 sentences without labels, as a Doccano import (`{"id","text","label":[]}`). **Use this one** (option A). |
| `sample-doccano.jsonl` | The same sentences pre-filled with Claude's labels, as a Doccano import (option B). |
| `sample-claude.jsonl` | Claude's labels in the project format, used for the comparison. |

The sample has 277 Claude entities.

## Option A: blind annotation (preferred)

This gives an unbiased agreement figure, because the annotator never sees Claude's labels.

1. Read [docs/03-ner-guideline.md](../../../docs/03-ner-guideline.md), version 0.2, including decisions D1–D22.
2. Import `sample-blank.jsonl` into Doccano (sequence labelling) or Label Studio, with the 18 labels: PERSON NORP FAC ORG GPE LOC PRODUCT EVENT WORK_OF_ART LAW LANGUAGE DATE TIME PERCENT MONEY QUANTITY ORDINAL CARDINAL.
3. Annotate all 100 sentences. At 4–6 sentences a minute, this takes about 20–30 minutes.
4. Export as JSONL to `human-A.jsonl` in this folder. Doccano's `label` format is accepted.
5. Compare:
   ```bash
   uv run python scripts/ner_annotations.py validate annotation/ner-test/human-check/human-A.jsonl
   uv run python scripts/ner_annotations.py agreement annotation/ner-test/human-check/human-A.jsonl annotation/ner-test/human-check/sample-claude.jsonl
   ```
   For comparison, two independent Claude passes agreed at an exact-match F1 of 0.963. Human–human agreement on OntoNotes-style NER is usually 0.85–0.95.

## Option B: review (faster)

Import `sample-doccano.jsonl`, correct whatever is wrong, export it to `human-B.jsonl`, and run the same `agreement` command. This is quicker, but it is biased towards accepting Claude's labels, so it gives an upper bound on agreement.

## What to do with the result

- **Agreement ≥ 0.90:** the Claude-annotated scores can be read as close to human-quality labels. Note the figure in docs/11.
- **Lower:** look at which labels disagree (the `agreement` output is per label). Settle the disagreements as new guideline decisions in docs/03. Then either fix the test set or report the 18-label scores with that uncertainty.

Please keep the human files in this folder, so the comparison can be rerun.

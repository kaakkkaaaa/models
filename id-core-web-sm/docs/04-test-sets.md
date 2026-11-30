# 04 · Frozen test sets

A frozen test set is never used for training, model selection, rule writing, LLM prompts or few-shot examples. Every augmentation in later phases is accepted only if it improves scores on these sets.

## What is frozen

Hashes are recorded in [`manifests/frozen-test-sets.sha256`](../manifests/frozen-test-sets.sha256). `weasel run check-frozen` fails if any of these files changes.

| Test set | Sentences | Layers | Purpose |
|---|---:|---|---|
| UD GSD test | 557 | UPOS, feats, lemma, deps, sentences | Main tagger/parser number |
| UD CSUI test | 374 | same | Formal news |
| UD PUD test | 1,000 | same | Translated news + Wikipedia; out-of-domain check |
| NERGRIT test | 209 | PERSON / ORG / PLACE | Baseline NER |
| NER UI test (fold 01) | 426 | PERSON / ORG / PLACE | Baseline NER |
| NER UGM test (fold 01) | 469 | + TIME / QUANTITY | Baseline NER |
| NERP test | 840 | PPL / PLC / EVT / IND / FNB (lowercase) | Information only, until NERP is truecased |
| Luthfi et al. (2014) gold | 100 docs | PERSON / ORG / PLACE | Wikipedia NER |
| **NER-18 batches** (`annotation/ner-test/batch-*.jsonl`) | 557 + 374 + 1,000 | 18 OntoNotes labels | **The NER test set for all 18 labels.** All three batches annotated by Claude, not human-verified ([11](11-ner18-test.md), batch 3: [13](13-pud-rules-human-check.md)). |

The NER-18 batches are the UD test sentences. Annotating NER on them gives one test set with all layers on the same text, like OntoNotes, and the text is already frozen and licensed CC BY-SA.

`freeze` is not part of the workflow. Re-running it overwrites the manifest, so it should only happen as a deliberate change.

## How to annotate the NER-18 test set

Batches 1 and 2 were annotated by Claude subagents following these steps ([11](11-ner18-test.md)); the final files are `annotated/batch-*.claude.final.jsonl`. Human annotators can follow the same steps for batch 3, or to review Claude's annotations.

**Do not edit the `batch-*.jsonl` files.** They define which sentences are in the test set, and their hashes are frozen. Annotators write to `annotation/ner-test/annotated/`.

1. **Tooling:** import a batch into Label Studio, Doccano or Argilla as span annotation over `text`, with the 18 labels from [03-ner-guideline.md](03-ner-guideline.md). Export to `annotation/ner-test/annotated/<batch>.<annotator>.jsonl` in the project format (`{"id", "text", "spans": [{"start","end","label"}]}`). Doccano's `label` format is also accepted.
2. **No pre-annotation:** annotate the test set from scratch. Model, rule or LLM suggestions would bias the test set towards the systems it is meant to judge.
3. **Agreement round first:** two annotators independently annotate the 200 ids in `double-annotation-ids.txt` (from batches 1 and 2). Then run:
   ```bash
   uv run python scripts/ner_annotations.py agreement annotated/A.jsonl annotated/B.jsonl
   ```
   Target overall exact-match F1 ≥ 0.85, and per label ≥ 0.75 where a label has ≥ 20 mentions. Below target: adjudicate disagreements together, add the decisions to the guideline's decision log, and repeat with a new 100-sentence sample.
4. **Remaining sentences:** single annotation, plus a second annotator who reviews every sentence (accept/correct).
5. **Validate and convert:**
   ```bash
   uv run python scripts/ner_annotations.py validate annotated/batch-1-gsd-test.final.jsonl
   uv run python scripts/ner_annotations.py to-spacy annotated/batch-1-gsd-test.final.jsonl annotated/batch-2-csui-test.final.jsonl corpus/ner/ner18-test.spacy
   ```
6. **Order:** batches 1 and 2 (931 sentences, native Indonesian text) first. Batch 3 (PUD) is translated text and optional.

At roughly 4–6 sentences a minute, batches 1 and 2 take one annotator about 3–4 hours, plus the agreement round and review.

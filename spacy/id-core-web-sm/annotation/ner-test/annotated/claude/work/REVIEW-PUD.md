# Instructions for the reviewing annotator (dev set)

Another annotator labelled these sentences with the 18 OntoNotes NER labels. You check every sentence and produce the final version. Precision matters: this is a frozen test set that models are judged on.

Working directory: `/Users/firqaaa/Documents/Python/others/models/id-core-web-sm`. Your chunk name (`CHUNK`, e.g. `batch-3-pud-test.part2`) is given in your task. All files are in `annotation/ner-test/annotated/claude/work/`.

1. **Read `docs/03-ner-guideline.md` completely,** including decisions D1–D22 (v0.2). They override any convention the first annotator chose.
2. **Read the first annotator's work:**
   - `CHUNK.raw.jsonl`: `{"id", "entities": [{"text", "label", "n"}], "note"}`, where `n` is which whole-word occurrence of the string in the sentence.
   - `CHUNK.input.jsonl`: the sentence texts.
   - `CHUNK.resolved.jsonl`: the same annotations as character offsets.
3. **Go through every sentence:**
   - check that every entity is present (missed numbers, dates, names);
   - check that labels follow the guideline and D1–D22;
   - check that boundaries are right: titles out of PERSON (D12), lowercase generic heads out (D6), approximators in (D1), punctuation and quotes out.

   Fix what is wrong. Don't change correct annotations for style. Settle the first annotator's notes where the guideline decides them.
4. **Don't look at anything else:** no model outputs, nothing under `training/`, `corpus/`, `metrics/` or `annotation/ner-claude/`, and no other annotation files in `annotation/ner-test/annotated/`, no `scripts/id_rules.py`, and no other chunks' files. No web.
5. **Output:** `CHUNK.reviewed.raw.jsonl`, in the same format, one line per sentence, same order, every id. Keep useful notes, and add one where you are still unsure. Then run:
   `uv run python scripts/ner_annotations.py resolve annotation/ner-test/annotated/claude/work/CHUNK.reviewed.raw.jsonl annotation/ner-test/annotated/claude/work/CHUNK.input.jsonl annotation/ner-test/annotated/claude/work/CHUNK.final.jsonl`
   It must report 0 problems and 0 missing.
6. Modify no other files.

**Reply with:**
- the number of sentences you changed;
- the number of entities added, removed, relabelled and re-bounded;
- the most common kinds of correction;
- at most 8 cases you are still unsure about, with ids.

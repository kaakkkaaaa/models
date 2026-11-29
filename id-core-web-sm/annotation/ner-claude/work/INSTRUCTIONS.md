# Instructions for annotators (Claude subagents)

You annotate Indonesian sentences with the 18 OntoNotes NER labels. Precision matters: the files become the dev set and training data for an NER model.

Working directory: `/Users/firqaaa/Documents/Python/others/models/id-core-web-sm`. Your chunk name (`CHUNK`) is given in your task, e.g. `train.part03`. All files are in `annotation/ner-claude/work/`.

1. **Read the guideline completely:** `docs/03-ner-guideline.md`, version 0.2, including the "Decisions from the first annotation round (v0.2)" table, D1–D22. Follow it exactly. Where it is silent, follow OntoNotes 5.0.
2. **Input:** `CHUNK.input.jsonl`, one sentence per line, `{"id", "text"}`. Read and annotate every sentence yourself. Many have no entities.
3. **Don't look at anything that could bias you:** no pipeline or model outputs, nothing under `training/`, `corpus/`, `metrics/` or `annotation/ner-test/`, no `scripts/id_rules.py`, and no other `*.raw.jsonl` / `*.resolved.jsonl` files in this folder. No web.
4. **Output:** write `CHUNK.raw.jsonl`, one line per input sentence, in the same order, with every id:
   `{"id": "...", "entities": [{"text": "<exact substring>", "label": "<LABEL>", "n": 1}], "note": "<optional; only for genuinely unsure cases>"}`
   - `text` is copied character for character from the sentence.
   - `n` is which occurrence of that string in the sentence (1 = first), counting only whole-word occurrences; `10` inside `110.000` doesn't count. When the same entity occurs twice, list it twice, with n=1 and n=2.
   - Labels: PERSON NORP FAC ORG GPE LOC PRODUCT EVENT WORK_OF_ART LAW LANGUAGE DATE TIME PERCENT MONEY QUANTITY ORDINAL CARDINAL.
   - List entities in order of appearance. Write `"entities": []` when there are none.
   - Write the file in pieces if it is long, but make sure the final file has every sentence exactly once.
5. **Check:**
   `uv run python scripts/ner_annotations.py resolve annotation/ner-claude/work/CHUNK.raw.jsonl annotation/ner-claude/work/CHUNK.input.jsonl annotation/ner-claude/work/CHUNK.resolved.jsonl`
   must report 0 problems and 0 sentences missing. Fix the file and rerun until it does.
6. **Review your own work once, sentence by sentence,** against the guideline:
   - missed numbers (CARDINAL, ORDINAL; `kedua` meaning "both" is CARDINAL by D7);
   - missed dates;
   - boundaries: titles out of PERSON, lowercase generic heads out (D6), approximators in (D1), quotes and punctuation out;
   - GPE/LOC/FAC/ORG and NORP/GPE (D2) confusions;
   - the same name labelled the same way throughout.

   Fix, and rerun the check.
7. Modify no other files.

**Reply with:** the number of sentences, the number of entities per label, and at most 10 of the hardest decisions you made, with ids.

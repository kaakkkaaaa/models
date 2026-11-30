# Instructions for annotators: NER-18 test set, batch 3 (PUD)

You annotate Indonesian sentences with the 18 OntoNotes NER labels. **This is a frozen test set** that models will be judged on, so precision matters above all. The sentences are UD Indonesian-PUD test sentences: news and Wikipedia text translated from English, so expect many foreign names.

Working directory: `/Users/firqaaa/Documents/Python/others/models/id-core-web-sm`. Your chunk name (`CHUNK`, e.g. `batch-3-pud-test.part3`) is given in your task. All files are in `annotation/ner-test/annotated/claude/work/`.

1. **Read the guideline completely:** `docs/03-ner-guideline.md`, version 0.2, including decisions D1–D22. Follow it exactly. Where it is silent, follow OntoNotes 5.0.
2. **Input:** `CHUNK.input.jsonl`, one sentence per line, `{"id", "text"}`. Read and annotate every sentence yourself.
3. **Don't look at anything that could bias you:**
   - no pipeline or model outputs;
   - nothing under `training/`, `corpus/`, `metrics/` or `annotation/ner-claude/`;
   - no `scripts/id_rules.py`;
   - no other annotation files in this folder or in `annotation/ner-test/annotated/`.

   Annotate from the guideline and your own reading only. No web.
4. **Output:** write `CHUNK.raw.jsonl`, one line per input sentence, in the same order, with every id:
   `{"id": "...", "entities": [{"text": "<exact substring>", "label": "<LABEL>", "n": 1}], "note": "<optional; only for genuinely unsure cases>"}`
   - `text` is copied character for character from the sentence.
   - `n` is which occurrence of that string in the sentence (1 = first). When the same entity occurs twice, list it twice, with n=1 and n=2. Afterwards, check in the resolved file that every span landed on the occurrence you meant. This matters especially when a short name also appears inside a longer name or word.
   - Labels: PERSON NORP FAC ORG GPE LOC PRODUCT EVENT WORK_OF_ART LAW LANGUAGE DATE TIME PERCENT MONEY QUANTITY ORDINAL CARDINAL.
   - Write `"entities": []` when there are none.
5. **Check:**
   `uv run python scripts/ner_annotations.py resolve annotation/ner-test/annotated/claude/work/CHUNK.raw.jsonl annotation/ner-test/annotated/claude/work/CHUNK.input.jsonl annotation/ner-test/annotated/claude/work/CHUNK.resolved.jsonl`
   must report 0 problems and 0 sentences missing. Fix the file and rerun until it does.
6. **Review your own work once, sentence by sentence:**
   - missed numbers and dates;
   - boundaries: titles out (D12), lowercase heads out (D6), approximators in (D1), quotes and punctuation out;
   - GPE/LOC/FAC/ORG and NORP/GPE (D2) confusions;
   - the same name labelled the same way throughout.

   Fix, and rerun the check.
7. Modify no other files.

**Reply with:** the number of sentences, the number of entities per label, and at most 10 of the hardest decisions you made, with ids.

"""Second pass over translate_absa.py output: spans that still contain " yang " often carry an
opinion clause ("staf yang ramah" for "staff members"). Ask the model to narrow each one to the
words that translate the English aspect. The answer must be a contiguous part of the old span;
its ordinal is recomputed from where the old span sits in the text. Rewrites the parquet files
in OUT_DIR/data and logs every change to OUT_DIR/refined.jsonl.

Usage: python refine_yang.py OUT_DIR [--host 127.0.0.1:11434] [--model gemma3:12b-it-qat]
"""

import argparse
import glob
import json
import os
import sys

import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from translate_absa import Ollama, nth_find, ordinal_at  # noqa: E402

SYSTEM = (
    "You check aspect alignments between an English review sentence and its Indonesian translation. "
    "You get the English sentence, an English aspect phrase, the Indonesian sentence, and a candidate "
    "Indonesian span that may contain extra words. Return the part of the candidate that translates "
    "exactly the English aspect phrase. Drop opinion or sentiment words and \"yang\" clauses that "
    "translate words outside the aspect phrase (e.g. friendly, great, cheap). Keep them only if the "
    "English aspect phrase itself contains the words they translate (e.g. aspect \"fresh ingredients\" "
    "keeps \"bahan yang segar\"). Copy character for character; the answer must be a contiguous part "
    "of the candidate.\n"
    "Examples:\n"
    "Aspect: staff members | Candidate: staf yang ramah -> {\"span\": \"staf\"}\n"
    "Aspect: fresh ingredients | Candidate: bahan-bahan yang segar -> {\"span\": \"bahan-bahan yang segar\"}\n"
    "Aspect: prices | Candidate: harga yang terjangkau -> {\"span\": \"harga\"}\n"
    'Reply with JSON only: {"span": "..."}'
)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("out")
    ap.add_argument("--host", default="127.0.0.1:11434")
    ap.add_argument("--model", default="gemma3:12b-it-qat")
    a = ap.parse_args()
    llm = Ollama(a.host, a.model)
    log = open(os.path.join(a.out, "refined.jsonl"), "w")
    for f in sorted(glob.glob(os.path.join(a.out, "data", "*.parquet"))):
        df = pd.read_parquet(f)
        changed = 0
        for i, r in df[df.span.str.contains(" yang ")].iterrows():
            old_pos = nth_find(r.text, r.span, r.ordinal)
            try:
                out = json.loads(llm.chat(
                    SYSTEM,
                    f"English: {r.text_en}\nAspect: {r.span_en}\nIndonesian: {r.text}\nCandidate: {r.span}",
                    fmt="json"))
                new = str(out.get("span", "")).strip()
            except Exception:
                new = ""
            ok = bool(new) and new != r.span and new in r.span and old_pos >= 0
            entry = {"file": os.path.basename(f), "span_en": r.span_en, "old": r.span, "new": new,
                     "applied": ok, "text": r.text}
            if ok:
                new_pos = old_pos + r.span.find(new)
                df.at[i, "span"] = new
                df.at[i, "ordinal"] = ordinal_at(r.text, new, new_pos)
                changed += 1
            log.write(json.dumps(entry, ensure_ascii=False) + "\n")
        df.to_parquet(f, index=False)
        print(f, "changed", changed)
    log.close()


if __name__ == "__main__":
    main()

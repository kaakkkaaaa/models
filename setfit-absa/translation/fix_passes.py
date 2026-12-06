"""Two fix-up passes over the translated ABSA datasets. The translations are never changed.

A. Ordinal check: for rows whose Indonesian span occurs more than once in `text`, number the
   occurrences ([1], [2], ...), mark the English aspect occurrence with ⟦ ⟧, and ask the model which
   Indonesian occurrence matches. Rows of one sentence that share a span must get different
   occurrences; if the answers collide, the English order is kept.
B. Recovery: rows dropped with "no aligned span" are extracted again, and the answer is matched
   loosely (ignoring case, runs of spaces, * and quotes) to an exact piece of `text`.

Usage: python fix_passes.py IN_DIR OUT_DIR SRC_DIR [--host 127.0.0.1:11434]
IN_DIR is a final out-<name> folder (data/, review.jsonl); OUT_DIR gets the updated copy plus
changes.jsonl listing every change.
"""

import argparse
import json
import os
import shutil
import sys

import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from translate_absa import EXTRACT_SYSTEM, Ollama, nth_find, trim_yang  # noqa: E402

ORD_SYSTEM = (
    "You align an English review sentence with its Indonesian translation. In the English sentence one "
    "aspect phrase is marked with ⟦ ⟧. In the Indonesian sentence every occurrence of its translation is "
    "numbered [1], [2], ... right before it. Say which numbered occurrence translates the marked English "
    "phrase, judging by the surrounding words. Reply with JSON only: {\"n\": NUMBER}"
)
SKIP = set("*\"'“”‘’")


def occurrences(text, sub):
    out, p = [], text.find(sub)
    while p >= 0:
        out.append(p)
        p = text.find(sub, p + 1)
    return out


def ask_occurrence(llm, text_en, span_en, ord_en, text, span):
    p_en = nth_find(text_en, span_en, ord_en)
    marked_en = text_en[:p_en] + "⟦" + span_en + "⟧" + text_en[p_en + len(span_en):]
    occ = occurrences(text, span)
    marked, last = [], 0
    for k, a in enumerate(occ, 1):
        marked += [text[last:a], f"[{k}]"]
        last = a
    marked.append(text[last:])
    try:
        n = int(json.loads(llm.chat(ORD_SYSTEM, f"English: {marked_en}\nIndonesian: {''.join(marked)}",
                                    fmt="json")).get("n"))
    except Exception:
        return None
    return n - 1 if 1 <= n <= len(occ) else None


def normalise(s):
    """Lowercased s without SKIP chars and with runs of whitespace as one space, plus a map back."""
    out, idx, prev_space = [], [], False
    for i, c in enumerate(s):
        if c in SKIP:
            continue
        if c.isspace():
            if prev_space:
                continue
            c, prev_space = " ", True
        else:
            prev_space = False
        out.append(c.lower())
        idx.append(i)
    return "".join(out), idx


def loose_find(text, answer):
    nt, idx = normalise(text)
    na, _ = normalise(answer.strip())
    na = na.strip()
    if not na:
        return None
    p = nt.find(na)
    if p < 0:
        return None
    a, b = idx[p], idx[p + len(na) - 1] + 1
    # keep paired marks together: an odd count of * or " means its partner sits just outside
    for c in "*\"'“”‘’":
        if text[a:b].count(c) % 2:
            if a > 0 and text[a - 1] == c:
                a -= 1
            elif b < len(text) and text[b] == c:
                b += 1
    return text[a:b].strip()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("inp")
    ap.add_argument("out")
    ap.add_argument("src")
    ap.add_argument("--host", default="127.0.0.1:11434")
    ap.add_argument("--model", default="gemma3:12b-it-qat")
    a = ap.parse_args()
    llm = Ollama(a.host, a.model)
    os.makedirs(os.path.join(a.out, "data"), exist_ok=True)
    review = [json.loads(l) for l in open(os.path.join(a.inp, "review.jsonl"))]
    changes = []
    new_review = []

    for split in ["train", "test"]:
        fn = f"{split}-00000-of-00001.parquet"
        df = pd.read_parquet(os.path.join(a.inp, "data", fn))
        src = pd.read_parquet(os.path.join(a.src, "data", fn))

        # ---- B: recover dropped rows (added first so pass A also checks their ordinals)
        added = []
        for r in review:
            if r["split"] != split or r["reason"] != "no aligned span":
                continue
            m = src[(src.text == r["text_en"]) & (src.span == r["span_en"])]
            ord_en = int(m.ordinal.iloc[0]) if len(m) else 0
            span, ans = None, ""
            for t in (0.0, 0.3):
                try:
                    ans = str(json.loads(llm.chat(
                        EXTRACT_SYSTEM,
                        f"English: {r['text_en']}\nAspect phrase: {r['span_en']}\nIndonesian: {r['text']}",
                        temperature=t, fmt="json")).get("span", ""))
                except Exception:
                    continue
                span = loose_find(r["text"], ans)
                if span:
                    span = trim_yang(span, r["span_en"])
                    break
            if not span:
                r = dict(r, reason="no aligned span (recovery pass also failed)", model_answer=ans)
                new_review.append(r)
                continue
            row = {"text": r["text"], "span": span, "label": r["label"], "ordinal": 0,
                   "text_en": r["text_en"], "span_en": r["span_en"], "ordinal_en": ord_en}
            added.append(row)
            changes.append({"pass": "B-recovered", "split": split, "span_en": r["span_en"], "span": span,
                            "text_en": r["text_en"], "text": r["text"]})
        if added:
            df = pd.concat([df, pd.DataFrame(added)], ignore_index=True)

        # ---- A: ordinal check for spans occurring more than once
        multi = [i for i, (t, s) in enumerate(zip(df.text, df.span)) if len(occurrences(t, s)) > 1]
        picks = {}
        for i in multi:
            r = df.iloc[i]
            picks[i] = ask_occurrence(llm, r.text_en, r.span_en, int(r.ordinal_en), r.text, r.span)
        # rows of one sentence sharing a span must get distinct occurrences
        groups = {}
        for i in multi:
            groups.setdefault((df.at[i, "text"], df.at[i, "span"]), []).append(i)
        for (text, span), rows in groups.items():
            n_occ = len(occurrences(text, span))
            chosen = [picks[i] for i in rows]
            if None in chosen or len(set(chosen)) < len(chosen):
                # fall back to English order, clipped to the occurrences available
                order = sorted(rows, key=lambda i: int(df.at[i, "ordinal_en"]))
                chosen_map = {i: min(k, n_occ - 1) for k, i in enumerate(order)} if len(rows) > 1 else \
                    {rows[0]: int(df.at[rows[0], "ordinal"])}
                how = "kept (model gave no usable answer)" if len(rows) == 1 else "English order (answers collided)"
            else:
                chosen_map = dict(zip(rows, chosen))
                how = "occurrence check"
            for i in rows:
                old, new = int(df.at[i, "ordinal"]), chosen_map[i]
                df.at[i, "ordinal"] = new
                if old != new:
                    changes.append({"pass": "A-ordinal", "split": split, "span_en": df.at[i, "span_en"],
                                    "span": span, "old": old, "new": new, "how": how,
                                    "text_en": df.at[i, "text_en"], "text": text})
                new_review.append({"split": split, "text_en": df.at[i, "text_en"], "span_en": df.at[i, "span_en"],
                                   "label": df.at[i, "label"], "text": text, "span": span, "ordinal": new,
                                   "reason": f"span occurs more than once; ordinal by {how} (row kept)"})

        # keep the source row order: sort by position of the English sentence in the source
        order = {t: k for k, t in enumerate(dict.fromkeys(src.text))}
        df["_o"] = df.text_en.map(order)
        df = df.sort_values(["_o", "ordinal_en"], kind="stable").drop(columns="_o").reset_index(drop=True)
        bad = sum(nth_find(t, s, int(o)) < 0 for t, s, o in zip(df.text, df.span, df.ordinal))
        assert bad == 0, f"{bad} rows with span not at ordinal"
        df.to_parquet(os.path.join(a.out, "data", fn), index=False)
        print(split, len(df), "rows")

    # carry over review entries no pass touched (e.g. manual-check drops)
    for r in review:
        if r["reason"] not in ("no aligned span",) and not r["reason"].startswith("extracted"):
            new_review.append(r)
    with open(os.path.join(a.out, "review.jsonl"), "w") as fh:
        for r in new_review:
            fh.write(json.dumps(r, ensure_ascii=False, default=str) + "\n")
    with open(os.path.join(a.out, "changes.jsonl"), "w") as fh:
        for c in changes:
            fh.write(json.dumps(c, ensure_ascii=False, default=str) + "\n")
    for f in ("README.md",):
        if os.path.exists(os.path.join(a.inp, f)):
            shutil.copy(os.path.join(a.inp, f), a.out)
    print(sum(c["pass"] == "B-recovered" for c in changes), "recovered,",
          sum(c["pass"] == "A-ordinal" for c in changes), "ordinals changed")


if __name__ == "__main__":
    main()

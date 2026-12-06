"""Translate a SetFit ABSA dataset (text, span, label, ordinal) into Indonesian with Ollama.

Spans are aligned in context. In the default --mode plain (used for the published datasets), each
distinct English sentence is translated once, then for every aspect the model copies the exact
Indonesian words that translate it from that translation; the answer is accepted only if it is an
exact substring, and `ordinal` is recounted in the Indonesian text. All rows of one English sentence
share one Indonesian text.

--mode tagged (an earlier approach, kept for reference) wraps every aspect span in a numbered tag
(<a1>...</a1>) and translates the sentence with the tags kept; rows whose tags break fall back to the
plain extraction. It produced glitches such as repeated words, so it was not used.

Rows that still fail go to a review file and are left out of the output.

Usage: python translate_absa.py SRC_DIR OUT_DIR [--host 127.0.0.1:11435] [--model gemma3:12b-it-qat] [--mode plain]
SRC_DIR holds data/{train,test}-*.parquet. Results are cached in OUT_DIR/cache.jsonl
(one line per English sentence), so a rerun resumes.
"""

import argparse
import glob
import hashlib
import json
import os
import re
import threading
import urllib.request
from concurrent.futures import ThreadPoolExecutor, as_completed

import pandas as pd

SYSTEM = (
    "You are a professional English-to-Indonesian translator of product and restaurant reviews. "
    "Translate the user's sentence into natural, fluent Indonesian (Bahasa Indonesia baku yang luwes, "
    "as a native reviewer would write it). Keep product names, brands, model numbers and widely used "
    "technical terms as Indonesians normally write them.\n"
    "The sentence contains numbered tags like <a1>...</a1> around aspect phrases. In your translation, "
    "put the same tag around the Indonesian words that translate that phrase in your sentence. "
    "Every tag must appear exactly once, must not be nested, and must wrap a non-empty phrase. "
    "Reply with the translated sentence only: no quotes, notes or explanations."
)

PLAIN_SYSTEM = (
    "You are a professional English-to-Indonesian translator of product and restaurant reviews. "
    "Translate the user's sentence into natural, fluent Indonesian (Bahasa Indonesia baku yang luwes, "
    "as a native reviewer would write it). Translate every part of the sentence faithfully, without "
    "adding, dropping or repeating words. Keep product names, brands, dish names, model numbers and "
    "widely used technical terms as Indonesians normally write them. Reply with the translated sentence only: "
    "no quotes, notes or explanations."
)

EXTRACT_SYSTEM = (
    "You align an English review sentence with its Indonesian translation. Given the English sentence, "
    "an aspect phrase from it, and the Indonesian translation, copy the words of the Indonesian translation "
    "that translate exactly that aspect phrase in this sentence: no more, no less. Leave out words that "
    "translate other parts of the English sentence (adjectives, opinions, verbs) unless they are inside "
    "the English aspect phrase. In particular never include opinion or sentiment words (e.g. bagus, buruk, "
    "memukau, sangat baik, mudah, enak, mahal) or a relative clause starting with \"yang\" unless the English "
    "aspect phrase itself contains those words. Include every word that translates a word of the aspect "
    "phrase (e.g. both \"tim\" and \"penjualan\" for \"sales team\"). Leave out determiners such as ini, itu, tersebut, kedua unless the English aspect phrase has them. Keep suffixes attached to the copied words (e.g. -nya). Copy character for "
    "character as one contiguous piece of the Indonesian text.\n"
    "Examples:\n"
    "English: The speed is incredible. | Aspect: speed | Indonesian: Kecepatannya luar biasa. -> {\"span\": \"Kecepatannya\"}\n"
    "English: the large tracking area is nice | Aspect: tracking area | Indonesian: area pelacakan yang luas itu bagus -> {\"span\": \"area pelacakan\"}\n"
    "English: No backlit keyboard. | Aspect: keyboard | Indonesian: Tidak ada keyboard backlit. -> {\"span\": \"keyboard\"}\n"
    "English: a soft rubber enclosure | Aspect: rubber enclosure | Indonesian: casing karet yang lembut -> {\"span\": \"casing karet\"}\n"
    "English: has a killer GUI | Aspect: GUI | Indonesian: memiliki GUI yang memukau -> {\"span\": \"GUI\"}\n"
    "English: lots of very good applications | Aspect: applications | Indonesian: banyak aplikasi yang sangat baik -> {\"span\": \"aplikasi\"}\n"
    "English: is easy to use | Aspect: use | Indonesian: mudah digunakan -> {\"span\": \"digunakan\"}\n"
    "English: the 'sales' team | Aspect: 'sales' team | Indonesian: tim 'penjualan' -> {\"span\": \"tim 'penjualan'\"}\n"
    "English: The Bagels taste great, both meats too | Aspect: meats | Indonesian: Bagel ini enak, kedua daging tersebut juga -> {\"span\": \"daging\"}\n"
    'Reply with JSON only: {"span": "..."}'
)

TAG_RE = re.compile(r"<a(\d+)>(.*?)</a\1>", re.S)
ANY_TAG = re.compile(r"</?a\d+>")


def nth_find(text, sub, n):
    """Position of the n-th (0-based) occurrence, counted like the source (overlapping)."""
    p = -1
    for _ in range(n + 1):
        p = text.find(sub, p + 1)
        if p < 0:
            return -1
    return p


def ordinal_at(text, sub, pos):
    """How many occurrences of sub start before pos (overlapping), i.e. the ordinal of the one at pos."""
    k, p = 0, text.find(sub)
    while 0 <= p < pos:
        k += 1
        p = text.find(sub, p + 1)
    return k


class Ollama:
    def __init__(self, host, model):
        self.url = f"http://{host}/api/chat"
        self.model = model

    def chat(self, system, user, temperature=0.0, fmt=None):
        body = {
            "model": self.model,
            "messages": [{"role": "system", "content": system}, {"role": "user", "content": user}],
            "stream": False,
            "keep_alive": -1,
            "options": {"temperature": temperature, "num_ctx": 2048, "num_predict": 512},
        }
        if fmt:
            body["format"] = fmt
        req = urllib.request.Request(self.url, json.dumps(body).encode(), {"Content-Type": "application/json"})
        with urllib.request.urlopen(req, timeout=300) as r:
            return json.loads(r.read())["message"]["content"].strip()


def plan(text, spans):
    """spans: list of (key, span, ordinal). Returns tagged text, {tag_id: key}, [keys left for extraction]."""
    located = []
    for key, s, o in spans:
        p = nth_find(text, s, o)
        located.append((p, p + len(s), key))
    # greedy non-overlapping selection, earliest start first, longer span wins ties
    chosen, rest, end = [], [], -1
    for a, b, key in sorted(located, key=lambda x: (x[0], -(x[1] - x[0]))):
        if a >= end:
            chosen.append((a, b, key))
            end = b
        else:
            rest.append(key)
    tags, out, last = {}, [], 0
    for i, (a, b, key) in enumerate(chosen, 1):
        tags[str(i)] = key
        out += [text[last:a], f"<a{i}>", text[a:b], f"</a{i}>"]
        last = b
    out.append(text[last:])
    return "".join(out), tags, rest


def parse_tagged(reply, tag_ids):
    reply = reply.strip().strip('"').strip()
    found = TAG_RE.findall(reply)
    ids = [i for i, _ in found]
    if sorted(ids) != sorted(tag_ids) or any(not s.strip() for _, s in found):
        return None
    # rebuild clean text while recording span positions
    clean, pos, last = [], {}, 0
    for m in TAG_RE.finditer(reply):
        clean.append(reply[last:m.start()])
        inner = m.group(2)
        if ANY_TAG.search(inner):
            return None
        start = sum(len(c) for c in clean)
        pos[m.group(1)] = (start, inner)
        clean.append(inner)
        last = m.end()
    clean.append(reply[last:])
    text = "".join(clean)
    if ANY_TAG.search(text):
        return None
    # normalise whitespace inside spans without moving positions: trim and shift
    res = {}
    for i, (start, inner) in pos.items():
        lead = len(inner) - len(inner.lstrip())
        s = inner.strip()
        res[i] = (s, ordinal_at(text, s, start + lead), start + lead)
    return text, res


def trim_yang(span, en_span):
    """Cut a trailing relative clause ("suasana yang hangat" -> "suasana") when the part before it
    already has at least as many words as the English aspect phrase."""
    head = span.split(" yang ", 1)[0]
    if head != span and head.strip() and len(head.split()) >= len(en_span.split()):
        return head.strip()
    return span


def extract(llm, en_text, en_span, id_text):
    for t in (0.0, 0.3):
        try:
            out = json.loads(llm.chat(EXTRACT_SYSTEM,
                                      f"English: {en_text}\nAspect phrase: {en_span}\nIndonesian: {id_text}",
                                      temperature=t, fmt="json"))
            s = str(out.get("span", "")).strip()
        except Exception:
            continue
        if s and s in id_text:
            return trim_yang(s, en_span)
    return None


def translate_sentence(llm, text, spans, mode="plain"):
    """spans: list of (key, span, ordinal, ...). Returns dict with id text and per-key results."""
    tagged, tags, rest = plan(text, [(k, s, o) for k, s, o in spans])
    en = {k: (s, o) for k, s, o in spans}
    result = {"id_text": None, "rows": {}, "method": "tagged", "failed": []}
    parsed = None
    for attempt, temp in enumerate((0.0, 0.3, 0.6) if mode == "tagged" else ()):
        try:
            reply = llm.chat(SYSTEM, tagged, temperature=temp)
        except Exception as e:  # network hiccup: count as failed attempt
            reply = ""
        parsed = parse_tagged(reply, list(tags))
        if parsed:
            break
    tagpos = {}
    if parsed:
        id_text, res = parsed
        for i, key in tags.items():
            tagpos[key] = res[i]  # (span, ordinal, start)
    else:
        result["method"] = "plain+extract" if mode == "tagged" else "plain"
        id_text = llm.chat(PLAIN_SYSTEM, text)
    result["id_text"] = id_text
    for key, (s_en, o_en) in en.items():
        s = extract(llm, text, s_en, id_text)
        tp = tagpos.get(key)
        if s is None:
            if tp is None:
                result["failed"].append(key)
                continue
            result["rows"][key] = {"span": tp[0], "ordinal": tp[1], "how": "tag"}
            continue
        occ, p = [], id_text.find(s)
        while p >= 0:
            occ.append(p)
            p = id_text.find(s, p + 1)
        row = {"span": s, "how": "extract", "tag_span": tp[0] if tp else None}
        if len(occ) == 1:
            row["ordinal"] = 0
        elif tp is not None and any(a < tp[2] + len(tp[0]) and tp[2] < a + len(s) for a in occ):
            # the occurrence that overlaps the tagged phrase
            row["ordinal"] = next(k for k, a in enumerate(occ) if a < tp[2] + len(tp[0]) and tp[2] < a + len(s))
        else:
            row["ordinal"] = o_en if o_en < len(occ) else 0
            row["ambiguous"] = True
        result["rows"][key] = row
    return result


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("src")
    ap.add_argument("out")
    ap.add_argument("--host", default=os.environ.get("OLLAMA_HOST", "127.0.0.1:11435"))
    ap.add_argument("--model", default="gemma3:12b-it-qat")
    ap.add_argument("--workers", type=int, default=4)
    ap.add_argument("--mode", choices=["plain", "tagged"], default="plain",
                    help="plain: translate the sentence, then extract each span from it; "
                         "tagged: translate with inline span tags first")
    ap.add_argument("--limit", type=int, default=0, help="only the first N sentences per split (testing)")
    a = ap.parse_args()
    os.makedirs(os.path.join(a.out, "data"), exist_ok=True)
    llm = Ollama(a.host, a.model)

    cache_path = os.path.join(a.out, "cache.jsonl")
    cache = {}
    if os.path.exists(cache_path):
        for line in open(cache_path):
            r = json.loads(line)
            cache[r["key"]] = r
    lock = threading.Lock()
    cache_f = open(cache_path, "a")

    splits = {}
    jobs = []
    for f in sorted(glob.glob(os.path.join(a.src, "data", "*.parquet"))):
        split = os.path.basename(f).split("-")[0]
        df = pd.read_parquet(f).reset_index(drop=True)
        splits[split] = (f, df)
        groups = list(df.groupby("text", sort=False))
        if a.limit:
            groups = groups[: a.limit]
        for text, g in groups:
            key = hashlib.sha1(f"{split}\x00{text}".encode()).hexdigest()
            spans = [(str(i), s, int(o)) for i, s, o in zip(g.index, g.span, g.ordinal)]
            if key not in cache:
                jobs.append((key, split, text, spans))

    print(f"{len(jobs)} sentences to translate ({len(cache)} cached)", flush=True)

    def work(job):
        key, split, text, spans = job
        try:
            r = translate_sentence(llm, text, spans, a.mode)
        except Exception as e:  # not cached: a rerun retries it
            print(f"  error ({e!r}) on: {text[:60]}", flush=True)
            return None
        r.update(key=key, split=split, text_en=text)
        with lock:
            cache_f.write(json.dumps(r, ensure_ascii=False) + "\n")
            cache_f.flush()
            cache[key] = r
        return r

    done = 0
    with ThreadPoolExecutor(a.workers) as ex:
        for fut in as_completed([ex.submit(work, j) for j in jobs]):
            fut.result()
            done += 1
            if done % 50 == 0 or done == len(jobs):
                print(f"  {done}/{len(jobs)}", flush=True)
    cache_f.close()

    stats = {}
    review = []
    for split, (f, df) in splits.items():
        rows = []
        st = {"rows": len(df), "kept": 0, "tag": 0, "extract": 0, "ambiguous": 0, "failed": 0,
              "plain_fallback_sentences": 0}
        for text, g in df.groupby("text", sort=False):
            key = hashlib.sha1(f"{split}\x00{text}".encode()).hexdigest()
            r = cache.get(key)
            if r is None:
                continue
            if r["method"] == "plain+extract":
                st["plain_fallback_sentences"] += 1
            for i, row in g.iterrows():
                t = r["rows"].get(str(i))
                if t is None:
                    st["failed"] += 1
                    review.append({"split": split, "text_en": text, "span_en": row.span, "label": row.label,
                                   "text": r["id_text"], "reason": "no aligned span"})
                    continue
                # final sanity check
                if nth_find(r["id_text"], t["span"], t["ordinal"]) < 0:
                    st["failed"] += 1
                    review.append({"split": split, "text_en": text, "span_en": row.span, "label": row.label,
                                   "text": r["id_text"], "span": t["span"], "reason": "span not found"})
                    continue
                st[t["how"]] += 1
                if t.get("ambiguous"):
                    st["ambiguous"] += 1
                    review.append({"split": split, "text_en": text, "span_en": row.span, "label": row.label,
                                   "text": r["id_text"], "span": t["span"], "ordinal": t["ordinal"],
                                   "reason": "extracted span occurs more than once; ordinal guessed (row kept)"})
                rows.append({"text": r["id_text"], "span": t["span"], "label": row.label,
                             "ordinal": t["ordinal"], "text_en": text, "span_en": row.span,
                             "ordinal_en": int(row.ordinal)})
                st["kept"] += 1
        out = pd.DataFrame(rows, columns=["text", "span", "label", "ordinal", "text_en", "span_en", "ordinal_en"])
        out.to_parquet(os.path.join(a.out, "data", os.path.basename(f)), index=False)
        stats[split] = st
    with open(os.path.join(a.out, "review.jsonl"), "w") as fh:
        for r in review:
            fh.write(json.dumps(r, ensure_ascii=False) + "\n")
    json.dump(stats, open(os.path.join(a.out, "stats.json"), "w"), indent=2)
    print(json.dumps(stats, indent=2))


if __name__ == "__main__":
    main()

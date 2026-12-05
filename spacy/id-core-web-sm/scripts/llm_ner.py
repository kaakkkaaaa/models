"""Add the five NER labels the gold sources lack (NORP, PRODUCT, EVENT,
WORK_OF_ART, LANGUAGE) with a local LLM, then the rule labels.

Usage:
  python scripts/llm_ner.py annotate IN.spacy OUT_JSONL [--model qwen3:8b] [--limit N]
      One LLM call per sentence; resumable (skips doc indexes already in OUT_JSONL).
  python scripts/llm_ner.py classify-missing OUT_JSONL IN.spacy [IN.spacy ...] [--model qwen3:8b]
      Spans that a source marked but our schema left missing (NERP IND/EVT,
      ORG spans neutralised by prepare_nerp.py) are classified once per
      distinct lowercased text as ORG / PRODUCT / EVENT / WORK_OF_ART / DATE / OTHER.
  python scripts/llm_ner.py merge-v2 IN.spacy [CLASSIFIED_JSONL PRESPLIT.spacy] OUT.spacy [--lexicon LEXICON_JSON]
      Fills classified missing spans (OTHER stays missing), then adds rule
      spans (scripts/id_rules.py) on O/missing tokens. PRESPLIT is the same
      file before split_place.py (same docs, same order): runs that were PLACE
      there are unresolved places, never filled with a classified label.
      Classify from the PRESPLIT files, where places are still entities.
      With --lexicon the rules run on the pipeline's own tokenization of each
      sentence (as at runtime) and are mapped back to the source tokens.
      --rules-conventions v0.2 builds the rule labels with guideline v0.2 spans.
  python scripts/llm_ner.py merge IN.spacy LLM_JSONL LEXICON_JSON OUT.spacy
      Adds LLM spans and rule spans (scripts/id_rules.py) to tokens that are O
      or missing; existing gold entities are never changed. A source span that
      was missing (e.g. NERP IND/EVT, UGM TIME/QUANTITY) is filled when an LLM
      or rule span covers exactly the same text.

Inputs are training/dev files only. Frozen test sets and the NER-18 batches
are never sent to the LLM. Output JSON is schema-constrained; spans are kept
only if their text occurs verbatim in the sentence (offsets are computed here,
never taken from the model).
"""

from __future__ import annotations

import argparse
import json
import os
import re
import sys
import time
import urllib.request
from pathlib import Path

import spacy
from spacy.tokens import DocBin
from spacy.util import filter_spans

sys.path.insert(0, str(Path(__file__).parent))

# Ollama server: OLLAMA_HOST as the ollama CLI reads it (host:port or a URL).
# Default is the local server; `pixi run colab-tunnel` serves Colab's on 127.0.0.1:11435.
_HOST = os.environ.get("OLLAMA_HOST", "127.0.0.1:11434")
OLLAMA = (_HOST if "://" in _HOST else f"http://{_HOST}").rstrip("/") + "/api/chat"
NEW_LABELS = ["NORP", "PRODUCT", "EVENT", "WORK_OF_ART", "LANGUAGE"]
SCHEMA = {"type": "object", "properties": {"entities": {"type": "array", "items": {
    "type": "object", "properties": {"text": {"type": "string"}, "label": {"type": "string", "enum": NEW_LABELS}},
    "required": ["text", "label"]}}}, "required": ["entities"]}

SYSTEM = """Anda anotator NER bahasa Indonesia (pedoman OntoNotes). Temukan HANYA entitas berjenis:
NORP = kebangsaan, suku, kelompok agama/politik (bukan partai): "warga [Jepang]", "suku [Batak]", "umat [Muslim]", "[WNI]".
PRODUCT = produk bermerek: kendaraan, gawai, perangkat lunak, makanan bermerek: "[iPhone 15]", "[Toyota Avanza]", "[Android]", "[Indomie]".
EVENT = peristiwa bernama: "[Piala Dunia 2022]", "[Asian Games]", "[Perang Dunia II]", "[Pemilu 2024]", "[Liga Champions]".
WORK_OF_ART = judul buku, lagu, film, acara TV, lukisan: "[Laskar Pelangi]", "[Indonesia Raya]".
LANGUAGE = nama bahasa: "bahasa [Inggris]", "bahasa [Jawa]".
Aturan: tulis teks persis seperti di kalimat; jangan sertakan kata umum seperti suku/warga/umat/bahasa;
abaikan orang, organisasi, partai, tempat, tanggal, angka; kata umum (konser, pemilu, rendang) bukan entitas.
Jika tidak ada, kembalikan {"entities": []}."""


CLASSES = ["ORG", "PRODUCT", "EVENT", "WORK_OF_ART", "DATE", "OTHER"]
CLASS_SCHEMA = {"type": "object", "properties": {"label": {"type": "string", "enum": CLASSES}}, "required": ["label"]}
CLASS_SYSTEM = """Anda anotator NER bahasa Indonesia (pedoman OntoNotes). Tentukan jenis FRASA dalam KALIMAT:
ORG = perusahaan, media, klub olahraga, lembaga, partai: detikcom, Google, Chelsea, KPK, Golkar.
PRODUCT = produk/merek: aplikasi, perangkat lunak, gawai, kendaraan, makanan bermerek: Android, iOS, iPhone, Avanza, Indomie.
          Platform yang dipakai sebagai aplikasi ("di Instagram", "lewat Twitter") = PRODUCT.
EVENT = peristiwa BERNAMA: Piala Dunia 2022, Liga Champions, Asian Games, Pemilu 2014, Olimpiade.
WORK_OF_ART = judul film, serial TV, lagu, buku, album: The Godfather, Daredevil, Laskar Pelangi.
DATE = hari raya / hari libur: Paskah, Natal, Lebaran, Imlek, Idul Fitri.
OTHER = kata umum, bukan nama (konser, wisuda, rapat, pemilu tanpa tahun, liga tanpa nama).
Jawab hanya JSON: {"label": "..."}."""


def classify(model: str, sentence: str, phrase: str) -> str:
    body = {"model": model, "stream": False, "think": False, "format": CLASS_SCHEMA,
            "options": {"temperature": 0, "num_predict": 15},
            "messages": [{"role": "system", "content": CLASS_SYSTEM},
                         {"role": "user", "content": f"KALIMAT: {sentence}\nFRASA: {phrase}"}]}
    req = urllib.request.Request(OLLAMA, data=json.dumps(body).encode(), headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=300) as r:
        content = json.load(r)["message"]["content"]
    try:
        lab = json.loads(content)["label"]
    except (json.JSONDecodeError, KeyError):
        return "OTHER"
    return lab if lab in CLASSES else "OTHER"


def missing_runs(doc):
    """Contiguous runs of missing (unknown-label) tokens, as spans."""
    runs, start = [], None
    for t in list(doc) + [None]:
        if t is not None and t.ent_iob == 0 and t.text.strip():
            start = t.i if start is None else start
        elif start is not None:
            runs.append(doc[start:t.i if t is not None else len(doc)])
            start = None
    return runs


def classify_missing(out: Path, srcs: list[Path], model: str) -> None:
    done = set()
    if out.exists():
        done = {json.loads(l)["text"] for l in open(out, encoding="utf8")}
    vocab = spacy.blank("id").vocab
    todo = {}
    for src in srcs:
        for doc in DocBin().from_disk(src).get_docs(vocab):
            for run in missing_runs(doc):
                key = run.text.lower()
                if key not in done and key not in todo and len(run) <= 8:
                    todo[key] = (run.text, doc.text[:400])
    t0 = time.time()
    with open(out, "a", encoding="utf8") as fh:
        for k, (key, (text, ctx)) in enumerate(todo.items()):
            fh.write(json.dumps({"text": key, "label": classify(model, ctx, text)}, ensure_ascii=False) + "\n")
            fh.flush()
            if k % 200 == 199:
                rate = (time.time() - t0) / (k + 1)
                print(f"  {k + 1}/{len(todo)}  {rate:.2f}s/span  eta {rate * (len(todo) - k - 1) / 60:.0f} min", flush=True)
    print(f"classified {len(todo)} distinct spans -> {out}")


def rule_spans_retokenized(rules, tokenizer, doc, counts):
    """Rule spans for `doc`, found on the pipeline's tokenization of its text.

    The rules are written for the UD-style tokenizer the pipeline uses at
    runtime. The NER sources keep their own tokens (`23/3/2016` as one token,
    so `Senin (23/3/2016)` could not match). Spans are mapped back to the
    source tokens by character offsets; a span that does not start and end on
    source token boundaries is skipped and counted.
    """
    if tokenizer is None:
        return rules.find(doc)
    spans = []
    for s in rules.find(tokenizer(doc.text)):
        mapped = doc.char_span(s.start_char, s.end_char, label=s.label_)
        if mapped is None:
            counts["rule-misaligned"] = counts.get("rule-misaligned", 0) + 1
        else:
            spans.append(mapped)
    return filter_spans(spans)


def merge_v2(src: Path, classified: Path | None, out: Path, presplit: Path | None = None,
             lexicon: str | None = None, rules_conventions: str = "v0.1") -> None:
    import id_rules

    labels = {}
    if classified and classified.exists():
        for l in open(classified, encoding="utf8"):
            r = json.loads(l)
            if r["label"] != "OTHER":
                labels[r["text"]] = r["label"]
    nlp = spacy.blank("id")
    rules = id_rules.RuleNER(nlp, conventions=rules_conventions)
    tokenizer = None
    if lexicon:
        from id_tokenizer import IndonesianUDTokenizer
        tokenizer = IndonesianUDTokenizer(nlp)
        tokenizer.initialize(lexicon_path=lexicon)
    db, counts = DocBin(), {}
    pre_docs = list(DocBin().from_disk(presplit).get_docs(nlp.vocab)) if presplit else None
    for n, doc in enumerate(DocBin().from_disk(src).get_docs(nlp.vocab)):
        ents = list(doc.ents)
        place_tokens = set()
        if pre_docs is not None:
            place_tokens = {t for e in pre_docs[n].ents if e.label_ == "PLACE" for t in range(e.start, e.end)}
        filled = []
        for run in missing_runs(doc):
            if place_tokens.intersection(range(run.start, run.end)):
                continue
            lab = labels.get(run.text.lower())
            if lab:
                filled.append(doc.char_span(run.start_char, run.end_char, label=lab))
                counts[f"llm:{lab}"] = counts.get(f"llm:{lab}", 0) + 1
        taken = {t for e in ents + filled for t in range(e.start, e.end)}
        rule_spans = [s for s in rule_spans_retokenized(rules, tokenizer, doc, counts)
                      if not taken.intersection(range(s.start, s.end))]
        for s in rule_spans:
            counts[s.label_] = counts.get(s.label_, 0) + 1
        new = ents + filled + rule_spans
        covered = {t for e in new for t in range(e.start, e.end)}
        missing = [doc[t.i:t.i + 1] for t in doc if t.ent_iob == 0 and t.i not in covered]
        doc.set_ents(new, missing=missing, default="outside")
        db.add(doc)
    db.to_disk(out)
    print(f"{src.name}: {len(db)} docs; added {dict(sorted(counts.items()))} -> {out}")


def ask(model: str, text: str) -> list[dict]:
    body = {"model": model, "stream": False, "think": False, "format": SCHEMA,
            "options": {"temperature": 0, "num_predict": 200},
            "messages": [{"role": "system", "content": SYSTEM}, {"role": "user", "content": text}]}
    req = urllib.request.Request(OLLAMA, data=json.dumps(body).encode(), headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=300) as r:
        content = json.load(r)["message"]["content"]
    try:
        ents = json.loads(content).get("entities", [])
    except json.JSONDecodeError:
        return []
    return [e for e in ents if isinstance(e, dict) and e.get("label") in NEW_LABELS and e.get("text", "").strip()]


def annotate(src: Path, out: Path, model: str, limit: int | None) -> None:
    done = set()
    if out.exists():
        done = {json.loads(l)["i"] for l in open(out, encoding="utf8")}
    vocab = spacy.blank("id").vocab
    docs = list(DocBin().from_disk(src).get_docs(vocab))
    todo = [i for i in range(len(docs)) if i not in done][: limit or None]
    t0 = time.time()
    with open(out, "a", encoding="utf8") as fh:
        for k, i in enumerate(todo):
            text = docs[i].text
            ents = ask(model, text) if len(text) < 2000 else []
            fh.write(json.dumps({"i": i, "entities": ents}, ensure_ascii=False) + "\n")
            fh.flush()
            if k % 200 == 199:
                rate = (time.time() - t0) / (k + 1)
                print(f"  {k + 1}/{len(todo)}  {rate:.2f}s/sentence  eta {rate * (len(todo) - k - 1) / 60:.0f} min",
                      flush=True)
    print(f"{src.name}: annotated {len(todo)} sentences -> {out}")


def merge(src: Path, llm: Path, lexicon: str, out: Path) -> None:
    import id_rules
    import id_tokenizer  # noqa: F401

    nlp = spacy.blank("id")
    rules = id_rules.RuleNER(nlp)
    llm_ents = {}
    for l in open(llm, encoding="utf8"):
        r = json.loads(l)
        llm_ents[r["i"]] = r["entities"]
    db = DocBin()
    counts = {}
    not_annotated = 0
    for i, doc in enumerate(DocBin().from_disk(src).get_docs(nlp.vocab)):
        if i not in llm_ents:
            not_annotated += 1
            continue  # never train on a sentence the LLM did not see (its new-label mentions would be O)
        gold = list(doc.ents)
        taken = {t for e in gold for t in range(e.start, e.end)}
        missing = {t.i for t in doc if t.ent_iob == 0}
        cands = []
        for e in llm_ents[i]:
            for m in re.finditer(re.escape(e["text"].strip()), doc.text):
                span = doc.char_span(m.start(), m.end(), label=e["label"])
                if span is not None:
                    cands.append(span)
        cands += rules.find(doc)
        new = [s for s in filter_spans(cands) if not taken.intersection(range(s.start, s.end))]
        for s in new:
            counts[s.label_] = counts.get(s.label_, 0) + 1
        new_tokens = {t for s in new for t in range(s.start, s.end)}
        still_missing = [doc[t:t + 1] for t in sorted(missing - new_tokens)]
        doc.set_ents(gold + new, missing=still_missing, default="outside")
        db.add(doc)
    db.to_disk(out)
    print(f"{src.name}: {len(db)} docs, added {counts}; skipped {not_annotated} not annotated -> {out}")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["annotate", "merge", "classify-missing", "merge-v2"])
    ap.add_argument("args", nargs="+")
    ap.add_argument("--model", default="qwen3:8b")
    ap.add_argument("--limit", type=int)
    ap.add_argument("--lexicon", help="merge-v2: tokenizer lexicon; rules then run on the pipeline's tokenization")
    ap.add_argument("--rules-conventions", default="v0.1", choices=["v0.1", "v0.2"],
                    help="merge-v2: span conventions of the rule labels (scripts/id_rules.py)")
    a = ap.parse_args()
    if a.cmd == "annotate":
        annotate(Path(a.args[0]), Path(a.args[1]), a.model, a.limit)
    elif a.cmd == "classify-missing":
        classify_missing(Path(a.args[0]), [Path(x) for x in a.args[1:]], a.model)
    elif a.cmd == "merge-v2":
        if len(a.args) == 4:
            merge_v2(Path(a.args[0]), Path(a.args[1]), Path(a.args[3]), Path(a.args[2]), a.lexicon,
                     a.rules_conventions)
        else:
            merge_v2(Path(a.args[0]), None, Path(a.args[-1]), lexicon=a.lexicon, rules_conventions=a.rules_conventions)
    else:
        merge(Path(a.args[0]), Path(a.args[1]), a.args[2], Path(a.args[3]))

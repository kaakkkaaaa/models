"""Label PLACE spans as GPE / LOC / FAC with a local LLM (Ollama).

Usage:
  python scripts/llm_place.py validate CORPUS_NER_DIR GAZETTEER_TSV OUT_JSON [--n 300] [--model qwen3:8b]
  python scripts/llm_place.py label UNRESOLVED_JSONL OUT_JSONL [--model qwen3:8b]

validate: asks the LLM about spans the head-word rules / Wikidata already
  resolved (training files only) and reports agreement per label. These spans
  are easier than the unresolved ones, so agreement is an upper bound.
label: labels each distinct unresolved span once (with one example sentence)
  and appends {"text", "label", "context"} lines; reruns skip done spans.

Prompts contain only the guideline and invented examples. No sentence from a
frozen test set is ever sent (inputs come from training/dev files only).
The model must answer with JSON matching a schema; temperature 0, no thinking.
"""

from __future__ import annotations

import argparse
import collections
import json
import os
import random
import sys
import time
import urllib.request
from pathlib import Path

import spacy
from spacy.tokens import DocBin

sys.path.insert(0, str(Path(__file__).parent))
from split_place import LLM_FILES, decide, load_gazetteer  # noqa: E402

# Ollama server: OLLAMA_HOST as the ollama CLI reads it (host:port or a URL).
# Default is the local server; `pixi run colab-tunnel` serves Colab's on 127.0.0.1:11435.
_HOST = os.environ.get("OLLAMA_HOST", "127.0.0.1:11434")
OLLAMA = (_HOST if "://" in _HOST else f"http://{_HOST}").rstrip("/") + "/api/chat"
LABELS = ["GPE", "LOC", "FAC", "ORG", "PERSON", "OTHER"]
SCHEMA = {"type": "object", "properties": {"label": {"type": "string", "enum": LABELS}}, "required": ["label"]}

SYSTEM = """Anda anotator NER bahasa Indonesia yang mengikuti pedoman OntoNotes.
Tentukan jenis entitas untuk FRASA yang diberikan, sesuai maknanya dalam KALIMAT.

GPE = wilayah yang punya pemerintahan: negara, provinsi, kabupaten, kota, kecamatan, kelurahan, desa, negara bagian.
      SEMUA nama kota (termasuk ibu kota dan kota di luar negeri) adalah GPE, bukan LOC.
      Contoh: Indonesia, Jawa Barat, Kabupaten Bogor, Surabaya, Bali (provinsi), California.
LOC = tempat geografis tanpa pemerintahan: gunung, sungai, laut, selat, pulau (bukan provinsi), benua, kawasan/region.
      Contoh: Gunung Merapi, Sungai Ciliwung, Selat Sunda, Pulau Jawa, Asia Tenggara, Timur Tengah.
FAC = bangunan atau infrastruktur buatan: bandara, stasiun, pelabuhan, jalan, jembatan, stadion, gedung, istana, masjid, monumen.
      Nama jalan (Jalan/Jl ...) selalu FAC.
      Contoh: Bandara Soekarno-Hatta, Jalan Sudirman, Stadion Gelora Bung Karno, Monas, Istana Negara.
ORG = organisasi (jika frasa sebenarnya organisasi, misalnya klub sepak bola atau lembaga).
PERSON = orang.
OTHER = bukan nama tempat sama sekali.

Jawab hanya dengan JSON: {"label": "<GPE|LOC|FAC|ORG|PERSON|OTHER>"}."""

FEWSHOT = [
    ("Wisatawan mendaki Gunung Rinjani setiap musim kemarau.", "Gunung Rinjani", "LOC"),
    ("Pemerintah Kota Medan menutup sekolah selama sepekan.", "Medan", "GPE"),
    ("Penumpang menunggu di Terminal 3 Bandara Kualanamu.", "Bandara Kualanamu", "FAC"),
    ("Delegasi dari Asia Selatan tiba kemarin.", "Asia Selatan", "LOC"),
    ("Ia lahir di Desa Sukamaju, Garut.", "Garut", "GPE"),
    ("Persib akan menjamu lawannya di Si Jalak Harupat.", "Si Jalak Harupat", "FAC"),
    # Validation showed the model calling cities LOC and streets LOC; both are fixed by the guideline.
    ("Konferensi itu digelar di Nairobi, Kenya.", "Nairobi", "GPE"),
    ("Demonstran berkumpul di Jalan Thamrin sejak pagi.", "Jalan Thamrin", "FAC"),
    ("Warga Kebayoran Baru mengeluhkan banjir.", "Kebayoran Baru", "GPE"),
    ("Kapal bersandar di Tanjung Priok kemarin.", "Tanjung Priok", "FAC"),
    ("Ia melatih Real Madrid selama tiga musim.", "Real Madrid", "ORG"),
]


def ask(model: str, sentence: str, phrase: str) -> str:
    msgs = [{"role": "system", "content": SYSTEM}]
    for s, p, l in FEWSHOT:
        msgs.append({"role": "user", "content": f"KALIMAT: {s}\nFRASA: {p}"})
        msgs.append({"role": "assistant", "content": json.dumps({"label": l})})
    msgs.append({"role": "user", "content": f"KALIMAT: {sentence}\nFRASA: {phrase}"})
    body = {"model": model, "messages": msgs, "format": SCHEMA, "stream": False, "think": False,
            "options": {"temperature": 0, "num_predict": 20}}
    req = urllib.request.Request(OLLAMA, data=json.dumps(body).encode(), headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=300) as r:
        content = json.load(r)["message"]["content"]
    try:
        label = json.loads(content)["label"]
    except (json.JSONDecodeError, KeyError):
        return "OTHER"
    return label if label in LABELS else "OTHER"


def validate(src: Path, gaz: Path, out: Path, n: int, model: str) -> None:
    g = load_gazetteer(gaz)
    nlp = spacy.blank("id")
    by_label = collections.defaultdict(dict)  # label -> text -> context
    for f in sorted(src.glob("*.spacy")):
        if f.stem not in LLM_FILES:
            continue
        for doc in DocBin().from_disk(f).get_docs(nlp.vocab):
            for e in doc.ents:
                if e.label_ == "PLACE":
                    label, why = decide(e.text, g)
                    if label and e.text not in by_label[label]:
                        by_label[label][e.text] = doc.text[:400]
    rng = random.Random(0)
    sample = []
    for label, items in by_label.items():
        k = min(len(items), n // 3)
        sample += [(t, c, label) for t, c in rng.sample(sorted(items.items()), k)]
    conf = collections.Counter()
    t0 = time.time()
    for i, (text, ctx, gold) in enumerate(sample):
        conf[(gold, ask(model, ctx, text))] += 1
        if i % 50 == 49:
            print(f"  {i + 1}/{len(sample)} ({time.time() - t0:.0f}s)")
    res = {"model": model, "n": len(sample), "per_label": {}}
    for gold in ("GPE", "LOC", "FAC"):
        row = {p: conf[(gold, p)] for p in LABELS if conf[(gold, p)]}
        tot = sum(row.values())
        res["per_label"][gold] = {"n": tot, "agreement": round(row.get(gold, 0) / max(tot, 1), 3), "answers": row}
        print(f"{gold}: agreement {res['per_label'][gold]['agreement']:.3f} on {tot}  {row}")
    agree = sum(conf[(l, l)] for l in ("GPE", "LOC", "FAC"))
    res["overall_agreement"] = round(agree / max(len(sample), 1), 3)
    print(f"overall agreement {res['overall_agreement']:.3f} ({agree}/{len(sample)}), {time.time() - t0:.0f}s")
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(res, indent=2))


def label(src: Path, out: Path, model: str) -> None:
    done = set()
    if out.exists():
        done = {json.loads(l)["text"] for l in open(out, encoding="utf8")}
    todo = [json.loads(l) for l in open(src, encoding="utf8")]
    todo = [r for r in todo if r["text"] not in done]
    t0 = time.time()
    with open(out, "a", encoding="utf8") as fh:
        for i, r in enumerate(todo):
            r["label"] = ask(model, r["context"], r["text"])
            fh.write(json.dumps(r, ensure_ascii=False) + "\n")
            fh.flush()
            if i % 100 == 99:
                print(f"  {i + 1}/{len(todo)} ({time.time() - t0:.0f}s)", flush=True)
    counts = collections.Counter(json.loads(l)["label"] for l in open(out, encoding="utf8"))
    print(f"labelled {len(todo)} new spans; totals {dict(counts)}")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["validate", "label"])
    ap.add_argument("args", nargs="+")
    ap.add_argument("--n", type=int, default=300)
    ap.add_argument("--model", default="qwen3:8b")
    a = ap.parse_args()
    if a.cmd == "validate":
        validate(Path(a.args[0]), Path(a.args[1]), Path(a.args[2]), a.n, a.model)
    else:
        label(Path(a.args[0]), Path(a.args[1]), a.model)

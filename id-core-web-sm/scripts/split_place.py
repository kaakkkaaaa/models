"""Split the coarse PLACE label into GPE / LOC / FAC (docs/03-ner-guideline.md).

Usage: python scripts/split_place.py CORPUS_NER_DIR GAZETTEER_TSV OUT_DIR [--decisions LLM_JSONL]

For each converted NER file (<source>-<split>.spacy) it writes
OUT_DIR/<source>-<split>.spacy where every PLACE span is either relabelled or,
if no rule decides it, set to *missing* (unknown type), so the model is never
taught a guess. Decision order:

1. exact GPE name in the gazetteer (Wikidata + mappings/gazetteer/overrides.tsv)
2. head word: Gunung/Selat/Pulau/... -> LOC; Bandara/Jalan/Stadion/... -> FAC;
   Provinsi/Kabupaten/Kota/... -> GPE; then any other exact gazetteer match
3. gazetteer name + compass word: Jakarta Pusat -> GPE, Asia Tenggara -> LOC
4. a decision from --decisions (scripts/llm_place.py), only for files listed
   in LLM_FILES (training data; test sets are never sent to the LLM)
5. otherwise unresolved -> missing

Unresolved spans in LLM_FILES are written to OUT_DIR/unresolved.jsonl for the LLM.

A report of coverage and the most frequent unresolved names is written to
OUT_DIR/place-split-report.json.
"""

from __future__ import annotations

import collections
import json
import sys
from pathlib import Path

import spacy
from spacy.tokens import DocBin

# Not head words, because many towns carry them: tanjung (Tanjung Batu), teluk (Teluk Betung),
# muara (Muara Dua), curug (Curug, Tangerang). Those spans go to the LLM instead.
LOC_HEADS = {"gunung", "pegunungan", "bukit", "sungai", "danau", "selat", "laut", "lautan", "pulau",
             "kepulauan", "samudra", "samudera", "lembah", "ngarai", "gurun", "semenanjung", "pantai",
             "hutan", "kawah", "dataran", "jazirah", "benua", "gugusan", "goa", "gua"}
FAC_HEADS = {"bandara", "stasiun", "pelabuhan", "terminal", "jalan", "jl", "jln", "tol", "jembatan",
             "stadion", "gedung", "istana", "masjid", "gereja", "pura", "vihara", "klenteng", "candi", "monumen",
             "tugu", "museum", "menara", "bendungan", "waduk", "hotel", "mal", "mall", "pasar", "alun-alun",
             "lapangan", "arena", "rutan", "lapas", "penjara", "benteng", "keraton", "kraton", "bundaran",
             "simpang", "gerbang", "apartemen", "kompleks", "sirkuit", "gelanggang", "graha", "wisma", "balai",
             "plaza", "tower", "bandara", "rsud", "rs", "rumah", "kantor", "kedutaan"}
GPE_HEADS = {"provinsi", "kabupaten", "kota", "kotamadya", "kecamatan", "desa", "kelurahan", "kampung",
             "distrik", "prefektur", "negara", "negeri", "dki", "diy", "nagari", "dusun", "kab", "kab."}
COMPASS = {"utara", "selatan", "timur", "barat", "tengah", "pusat", "raya", "tenggara", "barat daya",
           "barat laut", "timur laut"}


# Bare names from these classes are too ambiguous (villages share river names);
# such features are caught by head words (Gunung/Sungai/Danau) instead.
SKIP_CLASSES = {"mountain", "river", "lake"}


def load_gazetteer(path: Path) -> dict[str, str]:
    g = {}
    for line in open(path, encoding="utf8"):
        if line.startswith("#") or line.startswith("name\t"):
            continue
        name, label, cls = line.rstrip("\n").split("\t")
        if cls in SKIP_CLASSES:
            continue
        g[name] = label
        g.setdefault(name.lower(), label)
    overrides = path.with_name("overrides.tsv")
    if overrides.exists():
        for line in open(overrides, encoding="utf8"):
            if line.startswith("#") or line.startswith("name\t") or not line.strip():
                continue
            name, label, _ = line.rstrip("\n").split("\t")
            g[name] = label
            g[name.lower()] = label
    return g


def decide(text: str, g: dict[str, str]) -> tuple[str | None, str]:
    words = text.split()
    head = words[0].lower().rstrip(".")
    # an exact GPE name wins over head words (Tanjung Balai, Pulau Morotai regency names)
    for key in (text, text.title()):
        if g.get(key) == "GPE":
            return "GPE", "gazetteer"
    if head in LOC_HEADS and len(words) > 1:
        return "LOC", "head"
    if head in FAC_HEADS and len(words) > 1:
        return "FAC", "head"
    if head in GPE_HEADS and len(words) > 1:
        return "GPE", "head"
    for key in (text, text.lower(), text.title()):
        if key in g:
            return g[key], "gazetteer"
    if len(words) > 1 and words[-1].lower() in COMPASS:
        base = " ".join(words[:-1])
        for key in (base, base.lower(), base.title()):
            if key in g:
                return g[key], "gazetteer+compass"
    return None, "unresolved"


# Training/dev files whose unresolved spans may be labelled by the LLM.
LLM_FILES = {"nergrit-train", "nergrit-dev", "nerui-train", "nerui-dev", "nerugm-train", "nerugm-dev",
             "nerp-train.prepared", "nerp-dev.prepared"}


def main(src: Path, gaz: Path, out: Path, decisions_path: Path | None = None) -> None:
    g = load_gazetteer(gaz)
    decisions = {}
    if decisions_path and decisions_path.exists():
        for line in open(decisions_path, encoding="utf8"):
            d = json.loads(line)
            if d["label"] in ("GPE", "LOC", "FAC"):
                decisions[d["text"]] = d["label"]
    pending = collections.Counter()
    contexts = {}
    nlp = spacy.blank("id")
    out.mkdir(parents=True, exist_ok=True)
    report = {}
    for f in sorted(src.glob("*.spacy")):
        if f.stem.startswith("gold-"):
            continue
        how = collections.Counter()
        labels = collections.Counter()
        unresolved = collections.Counter()
        db = DocBin()
        for doc in DocBin().from_disk(f).get_docs(nlp.vocab):
            missing_tokens = {t.i for t in doc if t.ent_iob == 0}
            ents, missing = [], []
            for e in doc.ents:
                if e.label_ != "PLACE":
                    ents.append(e)
                    continue
                label, why = decide(e.text, g)
                if label is None and f.stem in LLM_FILES and e.text in decisions:
                    label, why = decisions[e.text], "llm"
                elif label is None and f.stem in LLM_FILES:
                    pending[e.text] += 1
                    contexts.setdefault(e.text, e.sent.text if doc.has_annotation("SENT_START") else doc.text)
                how[why] += 1
                if label:
                    labels[label] += 1
                    ents.append(doc.char_span(e.start_char, e.end_char, label=label))
                else:
                    unresolved[e.text] += 1
                    missing.append(e)
            # keep tokens that were already missing (out-of-schema spans) missing
            missing += [doc[i:i + 1] for i in sorted(missing_tokens)]
            doc.set_ents(ents, missing=missing, default="outside")
            db.add(doc)
        db.to_disk(out / f.name)
        total = sum(how.values())
        if total:
            report[f.stem] = {"place_spans": total, "resolved_share": round(1 - how["unresolved"] / total, 3),
                              "by_rule": dict(how), "labels": dict(labels),
                              "top_unresolved": unresolved.most_common(30)}
            print(f"{f.stem:24} PLACE {total:6}  resolved {report[f.stem]['resolved_share']:.1%}  {dict(labels)}")
        else:
            print(f"{f.stem:24} no PLACE spans")
    (out / "place-split-report.json").write_text(json.dumps(report, indent=2, ensure_ascii=False))
    with open(out / "unresolved.jsonl", "w", encoding="utf8") as fh:
        for text, n in pending.most_common():
            fh.write(json.dumps({"text": text, "count": n, "context": contexts[text][:400]}, ensure_ascii=False) + "\n")
    print(f"{len(pending)} distinct unresolved spans ({sum(pending.values())} occurrences) in training files "
          f"-> {out / 'unresolved.jsonl'}")


if __name__ == "__main__":
    import argparse

    ap = argparse.ArgumentParser()
    ap.add_argument("src", type=Path)
    ap.add_argument("gazetteer", type=Path)
    ap.add_argument("out", type=Path)
    ap.add_argument("--decisions", type=Path)
    a = ap.parse_args()
    main(a.src, a.gazetteer, a.out, a.decisions)

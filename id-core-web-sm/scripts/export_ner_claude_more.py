"""Export the second batch of sentences for 18-label NER annotation by an LLM
(docs/12-ner18-claude-data.md §5).

Usage: python scripts/export_ner_claude_more.py ASSETS_UD_DIR WIKI_JSONL OUT_DIR [--wiki-per-label 400]
       python scripts/export_ner_claude_more.py ASSETS_UD_DIR WIKI_JSONL OUT_DIR --batch3

--batch3 (docs/14): 2,000 more Wikipedia sentences into train3/wiki-targeted2.jsonl,
weighted towards the labels and text types where 0.6.x still errs: PRODUCT 600,
music/entertainment/company organisations 400, WORK_OF_ART 400, EVENT 300,
LAW 300. Sentences in any earlier batch are skipped.

Outputs (project format, {"id", "source", "text", "spans": []}):
  train2/gsd-rest.jsonl        every leak-filtered UD GSD train sentence not in
                               the first batch (train/ud-train.jsonl)
  train2/wiki-targeted.jsonl   Indonesian Wikipedia sentences picked by cue words
                               for the weakest labels (PRODUCT, EVENT, WORK_OF_ART,
                               LAW, FAC), WIKI_PER_LABEL per label

The Wikipedia text is the filtered paragraph file made for tok2vec pretraining
(`prepare_pretrain.py wikipedia`, assets/pretrain/wikipedia-id.jsonl), split
into sentences of 10-45 words. Every candidate sentence that shares a run of 5
words with a sentence of any frozen test set is dropped: the UD test sets
(GSD, CSUI, PUD) and the NER test sets (NERGRIT, NER UI, NER UGM, NERP and the
Luthfi Wikipedia gold standard, which is Wikipedia text). Sentences already
exported for annotation are skipped. Seeded, so the output is reproducible.
"""

from __future__ import annotations

import argparse
import json
import random
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from common import read_conllu  # noqa: E402
from export_ner_claude_batches import NGRAM, grams, recs  # noqa: E402

SEED = 0
SENT_SPLIT = re.compile(r"(?<=[.!?])\s+(?=[\"'“(]?[A-Z0-9])")
NER_TESTS = ["corpus/ner/nergrit-test.spacy", "corpus/ner/nerui-test.spacy", "corpus/ner/nerugm-test.spacy",
             "corpus/ner/nerp-test.truecased.spacy", "corpus/ner/singgalang-gold-test.spacy"]
CUES = {
    "WORK_OF_ART": r"\b(?:film|novel|album|lagu|singel|buku|serial|lukisan|drama|sinetron|opera|puisi|komik)\s+[\"“]?[A-Z]",
    "PRODUCT": r"\b(?:merek|produk|ponsel|telepon pintar|mobil|sepeda motor|pesawat|kapal|aplikasi|perangkat lunak|"
               r"sistem operasi|konsol|senapan|kereta api|kendaraan|permainan video)\s+[A-Z]"
               r"|\b(?:iPhone|iPad|Android|Windows|PlayStation|Xbox|Galaxy|Toyota|Honda|Boeing|Airbus|Avanza)\b",
    "EVENT": r"\b(?:Piala|Olimpiade|Perang|Festival|Kejuaraan|Pemilu|Pertempuran|Konferensi|Kongres|Revolusi|"
             r"Tragedi|Gempa|Pekan Olahraga|Asian Games|SEA Games|Liga)\s+[A-Z0-9]",
    "LAW": r"\b(?:UU|Undang-Undang|Peraturan Pemerintah|Perpres|Perda|Keppres|KUHP|UUD|Konvensi|Perjanjian|Traktat|"
           r"Deklarasi|Piagam)\b",
    "FAC": r"\b(?:Stadion|Bandara|Bandar Udara|Jalan|Jembatan|Masjid|Gereja|Candi|Museum|Istana|Monumen|Stasiun|"
           r"Pelabuhan|Gedung|Menara|Benteng|Terminal)\s+[A-Z]",
}


CUES3 = {
    "PRODUCT": CUES["PRODUCT"] + r"|\b(?:laptop|tablet|kamera|rudal|tank|senapan serbu|minuman|makanan ringan|sabun|"
               r"kosmetik|model|varian|seri)\s+[A-Z]"
               r"|\b(?:Samsung|Nokia|Xiaomi|Oppo|Nintendo|Suzuki|Yamaha|Mitsubishi|Xenia|Indomie|Coca-Cola|Pepsi|"
               r"MacBook|Tesla|Kijang|Innova|Vespa|Linux|iOS)\b",
    "ORG_ENT": r"\b(?:band|grup musik|grup vokal|boy band|girl group|grup idola|label rekaman|perusahaan rekaman|"
               r"stasiun televisi|stasiun radio|majalah|surat kabar|harian|rumah produksi|studio|klub sepak bola|"
               r"perusahaan)\s+[\"“]?[A-Z]",
    "WORK_OF_ART": CUES["WORK_OF_ART"] + r"|\b(?:serial televisi|acara televisi|permainan video|sinetron|anime|manga)\s+[\"“]?[A-Z]",
    "EVENT": CUES["EVENT"],
    "LAW": CUES["LAW"],
}
QUOTA3 = {"PRODUCT": 600, "ORG_ENT": 400, "WORK_OF_ART": 400, "EVENT": 300, "LAW": 300}


def test_grams(src: Path) -> set:
    import spacy
    from spacy.tokens import DocBin

    texts = [s.text for f in ("id_gsd-ud-test.conllu", "id_csui-ud-test.conllu", "id_pud-ud-test.conllu")
             for s in read_conllu(src / f)]
    vocab = spacy.blank("id").vocab
    for f in NER_TESTS:
        texts += [d.text for d in DocBin().from_disk(f).get_docs(vocab)]
    print(f"frozen test sentences: {len(texts):,}")
    return set().union(*(grams(t) for t in texts))


def write(path: Path, rows: list[dict]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding="utf8") as fh:
        for r in rows:
            fh.write(json.dumps(r, ensure_ascii=False) + "\n")
    print(f"{path}: {len(rows)} sentences")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("src", type=Path)
    ap.add_argument("wiki", type=Path)
    ap.add_argument("out", type=Path)
    ap.add_argument("--wiki-per-label", type=int, default=400)
    ap.add_argument("--batch3", action="store_true")
    a = ap.parse_args()
    if a.batch3:
        return batch3(a)
    tg = test_grams(a.src)
    first = [a.out / "dev" / "gsd-dev.jsonl", a.out / "dev" / "csui-heldout.jsonl", a.out / "train" / "ud-train.jsonl"]
    done = {json.loads(l)["text"] for f in first for l in open(f, encoding="utf8")}

    gsd = [r for r in recs(a.src / "id_gsd-ud-train.conllu", "ud-gsd-train")
           if r["text"].strip() and not grams(r["text"]) & tg and r["text"] not in done]
    write(a.out / "train2" / "gsd-rest.jsonl", gsd)
    done |= {r["text"] for r in gsd}

    cues = {k: re.compile(v) for k, v in CUES.items()}
    pools = {k: [] for k in CUES}
    for line in open(a.wiki, encoding="utf8"):
        for s in SENT_SPLIT.split(json.loads(line)["text"]):
            n = len(s.split())
            if not 10 <= n <= 45 or s in done:
                continue
            hits = [k for k, c in cues.items() if c.search(s)]
            if hits:
                pools[min(hits, key=lambda k: len(pools[k]))].append(s)
    rng = random.Random(SEED)
    picked, seen = [], set()
    for k in CUES:
        rng.shuffle(pools[k])
        taken = 0
        for s in pools[k]:
            if taken == a.wiki_per_label:
                break
            if s in seen or grams(s) & tg:
                continue
            seen.add(s)
            picked.append({"id": f"wiki-{k.lower()}-{taken + 1}", "source": f"wikipedia-cue-{k}", "text": s, "spans": []})
            taken += 1
        print(f"  {k}: {len(pools[k]):,} candidates, {taken} picked")
    write(a.out / "train2" / "wiki-targeted.jsonl", picked)


def batch3(a) -> None:
    tg = test_grams(a.src)
    earlier = [a.out / "dev" / "gsd-dev.jsonl", a.out / "dev" / "csui-heldout.jsonl", a.out / "train" / "ud-train.jsonl",
               a.out / "train2" / "gsd-rest.jsonl", a.out / "train2" / "wiki-targeted.jsonl"]
    done = {json.loads(l)["text"] for f in earlier for l in open(f, encoding="utf8")}
    cues = {k: re.compile(v) for k, v in CUES3.items()}
    pools = {k: [] for k in CUES3}
    for line in open(a.wiki, encoding="utf8"):
        for s in SENT_SPLIT.split(json.loads(line)["text"]):
            if not 10 <= len(s.split()) <= 45 or s in done:
                continue
            hits = [k for k, c in cues.items() if c.search(s)]
            if hits:
                pools[min(hits, key=lambda k: len(pools[k]) / QUOTA3[k])].append(s)
    rng = random.Random(SEED + 3)
    picked, seen = [], set()
    for k, quota in QUOTA3.items():
        rng.shuffle(pools[k])
        taken = 0
        for s in pools[k]:
            if taken == quota:
                break
            if s in seen or grams(s) & tg:
                continue
            seen.add(s)
            picked.append({"id": f"wiki3-{k.lower()}-{taken + 1}", "source": f"wikipedia-cue-{k}", "text": s, "spans": []})
            taken += 1
        print(f"  {k}: {len(pools[k]):,} candidates, {taken} picked")
    write(a.out / "train3" / "wiki-targeted2.jsonl", picked)


if __name__ == "__main__":
    main()

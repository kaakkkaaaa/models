"""Parse pre-tokenized sentences with Stanza (Indonesian, GSD models).

Usage:
  python scripts/stanza_parse.py eval ASSETS_UD_DIR OUT_JSON
      UPOS / UAS / LAS of Stanza on the UD test sets, given gold words
      (evaluation only, nothing is trained on these).
  python scripts/stanza_parse.py parse IN_JSONL OUT_JSONL
      IN: {"id", "words": [...]} per line; OUT adds "upos", "heads" (1-based, 0 = root), "deps", "lemmas".

Stanza gets our tokenization (tokenize_pretokenized), so its trees line up
token-for-token with spaCy's for the agreement filter.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import stanza

sys.path.insert(0, str(Path(__file__).parent))
from common import read_conllu  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent


def pipeline():
    return stanza.Pipeline("id", dir=str(ROOT / "assets/stanza"), processors="tokenize,pos,lemma,depparse",
                           tokenize_pretokenized=True, download_method=None, verbose=False)


def run(nlp, batch: list[list[str]]):
    doc = nlp(batch)
    out = []
    for s in doc.sentences:
        out.append({"upos": [w.upos for w in s.words], "heads": [w.head for w in s.words],
                    "deps": [w.deprel for w in s.words], "lemmas": [w.lemma for w in s.words]})
    return out


def evaluate(src: Path, out: Path) -> None:
    nlp = pipeline()
    res = {}
    for name in ["id_gsd-ud-test.conllu", "id_csui-ud-test.conllu", "id_pud-ud-test.conllu"]:
        sents = read_conllu(src / name)
        n = upos = uas = las = 0
        for i in range(0, len(sents), 64):
            chunk = sents[i:i + 64]
            for g, p in zip(chunk, run(nlp, [s.words for s in chunk])):
                for k in range(len(g.words)):
                    n += 1
                    upos += g.upos[k] == p["upos"][k]
                    if g.heads[k] == p["heads"][k]:
                        uas += 1
                        las += g.deps[k] == p["deps"][k]
        res[name] = {"upos": round(upos / n, 4), "uas": round(uas / n, 4), "las": round(las / n, 4)}
        print(f"{name}: UPOS {100 * upos / n:.2f}  UAS {100 * uas / n:.2f}  LAS {100 * las / n:.2f}")
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(res, indent=2))


def parse(src: Path, out: Path) -> None:
    nlp = pipeline()
    rows = [json.loads(l) for l in open(src, encoding="utf8")]
    with open(out, "w", encoding="utf8") as fh:
        for i in range(0, len(rows), 128):
            chunk = rows[i:i + 128]
            for r, p in zip(chunk, run(nlp, [r["words"] for r in chunk])):
                fh.write(json.dumps({**r, **p}, ensure_ascii=False) + "\n")
            if i % 5120 == 0:
                print(f"  {i + len(chunk)}/{len(rows)}", flush=True)


if __name__ == "__main__":
    cmd = sys.argv[1]
    if cmd == "eval":
        evaluate(Path(sys.argv[2]), Path(sys.argv[3]))
    else:
        parse(Path(sys.argv[2]), Path(sys.argv[3]))

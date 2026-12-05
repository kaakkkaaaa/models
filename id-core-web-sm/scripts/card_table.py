"""Writes the spaCy-style "Feature | Description" table of a model card from the release's meta.json.

Usage: python card_table.py MODEL_DIR CARD [EXTRA_ROW ...]
  MODEL_DIR  the packaged release (training/id_core_web_X-VERSION), read for meta.json
  CARD       model-card/README.md; the first table under the title (the old `| | |` table or a table this
             script wrote) is replaced. Its Size and Speed rows are kept.
  EXTRA_ROW  "Feature=Description", added after spaCy (e.g. the spacy-transformers range for trf)
"""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path

LINKS = {  # meta source name prefix -> URL
    "UD Indonesian-GSD": "https://github.com/UniversalDependencies/UD_Indonesian-GSD",
    "UD Indonesian-CSUI": "https://github.com/UniversalDependencies/UD_Indonesian-CSUI",
    "NERGRIT (IndoNLU)": "https://github.com/IndoNLP/indonlu",
    "NERP (IndoNLU)": "https://github.com/IndoNLP/indonlu",
    "NER UI / NER UGM (IndoLEM)": "https://github.com/indolem/indolem",
    "Wikidata": "https://www.wikidata.org",
    "spacy-lookups-data": "https://github.com/explosion/spacy-lookups-data",
    "IDN Tagged Corpus": "https://github.com/famrashel/idn-tagged-corpus",
    "Indonesian Wikipedia 2023-11-01": "https://dumps.wikimedia.org/idwiki/",
    "Indo4B": "https://github.com/IndoNLP/indonlu",
    "fastText": "https://fasttext.cc/docs/en/crawl-vectors.html",
    "indolem/indobert-base-uncased": "https://huggingface.co/indolem/indobert-base-uncased",
}
AUTHOR = "[firqaaa](https://huggingface.co/firqaaa)"
KEEP = ("Size", "Speed")


def code(names: list[str]) -> str:
    return ", ".join(f"`{n}`" for n in names)


def source(s: dict) -> str:
    name = s["name"]
    url = next((u for k, u in sorted(LINKS.items(), key=lambda kv: -len(kv[0])) if name.startswith(k)), None)
    # the LLM-annotated NER sets are this project's own data and have no link
    if url and "annotated by an LLM" not in name:
        name = f"[{name}]({url})"
    return f"{name}: {s['license']}"


def main() -> None:
    model, card = Path(sys.argv[1]), Path(sys.argv[2])
    extra = [a.split("=", 1) for a in sys.argv[3:]]
    meta = json.loads((model / "meta.json").read_text())
    text = card.read_text()
    m = re.search(r"^\|(?: Feature)? \|(?: Description)? \|\n\|---\|---\|\n(?:\|.*\|\n)+", text, re.M)
    if not m:
        sys.exit(f"{card}: no table found")
    old = {r.split(" | ", 1)[0].strip("| ").strip("*"): r.split(" | ", 1)[1].rstrip(" |")
           for r in m.group(0).splitlines()[2:]}
    v = meta["vectors"]
    seen, sources = set(), []
    for s in meta["sources"]:  # 0.6.x metas list the lemma lookup table twice
        key = "spacy-lookups-data" if s["name"].startswith("spacy-lookups-data") else s["name"]
        if key not in seen:
            seen.add(key)
            sources.append(source(s))
    rows = [("Name", f"`{meta['lang']}_{meta['name']}`"),
            ("Version", f"`{meta['version']}`"),
            ("spaCy", f"`{meta['spacy_version']}`"),
            *[(k, d) for k, d in extra],
            ("Default Pipeline", code(meta["pipeline"])),
            ("Components", code(meta["components"])),
            ("Vectors", f"{v['keys']} keys, {v['vectors']} unique vectors ({v['width']} dimensions)"),
            ("Sources", "<br>".join(sources)),
            ("License", meta["license"]),
            ("Author", AUTHOR),
            *[(k, old[k]) for k in KEEP if k in old]]
    table = "| Feature | Description |\n|---|---|\n" + "".join(f"| **{k}** | {d} |\n" for k, d in rows)
    card.write_text(text[:m.start()] + table + text[m.end():])
    print(f"{card}: {len(rows)} rows")


if __name__ == "__main__":
    main()

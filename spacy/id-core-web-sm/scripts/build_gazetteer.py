"""Build GPE / LOC name lists from Wikidata (CC0) for splitting PLACE spans.

Usage: python scripts/build_gazetteer.py OUT_TSV

Each row: name<TAB>label<TAB>class. Names are Indonesian labels and aliases,
plus English labels (many foreign place names are written the same way).
The output is committed (mappings/gazetteer/places.tsv) with the query date,
because Wikidata changes over time.
"""

from __future__ import annotations

import datetime
import json
import sys
import time
import urllib.parse
import urllib.request
from pathlib import Path

ENDPOINT = "https://query.wikidata.org/sparql"
UA = "id-core-web-sm-gazetteer/0.1 (research script; spaCy pipeline data)"

# (label, class description, SPARQL selector binding ?x)
QUERIES = [
    ("GPE", "country", "VALUES ?c { wd:Q6256 wd:Q3624078 } ?x wdt:P31 ?c ."),
    ("GPE", "province of Indonesia", "?x wdt:P31 wd:Q5098 ."),
    ("GPE", "regency of Indonesia", "?x wdt:P31 wd:Q3191695 ."),
    ("GPE", "city of Indonesia", "?x wdt:P31 wd:Q3199141 ."),
    ("GPE", "capital", "?country wdt:P36 ?x . ?country wdt:P31 wd:Q3624078 ."),
    ("GPE", "city >= 200k", "?x wdt:P31 wd:Q515 ; wdt:P1082 ?pop . FILTER(?pop >= 200000)"),
    ("GPE", "big city", "?x wdt:P31 wd:Q1549591 ."),
    ("GPE", "first-level subdivision", "?x wdt:P31/wdt:P279 wd:Q10864048 ."),
    ("LOC", "continent", "?x wdt:P31 wd:Q5107 ."),
    ("LOC", "geographic region", "?x wdt:P31 wd:Q82794 . ?x rdfs:label ?l0 . FILTER(LANG(?l0) = 'id')"),
    ("LOC", "island", "?x wdt:P31 wd:Q23442 . ?x rdfs:label ?l0 . FILTER(LANG(?l0) = 'id')"),
    ("LOC", "sea", "?x wdt:P31 wd:Q165 ."),
    ("LOC", "ocean", "?x wdt:P31 wd:Q9430 ."),
    ("LOC", "strait", "?x wdt:P31 wd:Q37901 . ?x rdfs:label ?l0 . FILTER(LANG(?l0) = 'id')"),
    ("LOC", "mountain", "?x wdt:P31 wd:Q8502 ; wdt:P17 wd:Q252 ."),
    ("LOC", "volcano", "?x wdt:P31 wd:Q8072 ; wdt:P17 wd:Q252 ."),
    ("LOC", "river", "?x wdt:P31 wd:Q4022 ; wdt:P17 wd:Q252 ."),
    ("LOC", "lake", "?x wdt:P31 wd:Q23397 ; wdt:P17 wd:Q252 ."),
]

TEMPLATE = """
SELECT DISTINCT ?name WHERE {{
  {sel}
  {{ ?x rdfs:label ?name . FILTER(LANG(?name) IN ("id", "en")) }}
  UNION
  {{ ?x skos:altLabel ?name . FILTER(LANG(?name) = "id") }}
}}
"""


def run(query: str) -> list[str]:
    url = ENDPOINT + "?" + urllib.parse.urlencode({"query": query, "format": "json"})
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "application/sparql-results+json"})
    for attempt in range(3):
        try:
            with urllib.request.urlopen(req, timeout=120) as r:
                data = json.load(r)
            return [b["name"]["value"] for b in data["results"]["bindings"]]
        except Exception as e:  # noqa: BLE001 - retry on timeouts / 429
            print(f"  retry {attempt + 1}: {e}")
            time.sleep(65)
    raise RuntimeError("query failed")


def keep(name: str) -> bool:
    # Proper-noun-looking names only; drops lowercase aliases and very short codes
    return len(name) >= 2 and name[:1].isupper() and len(name) <= 60 and "(" not in name


def main(out: Path) -> None:
    rows = {}
    for label, cls, sel in QUERIES:
        names = [n for n in run(TEMPLATE.format(sel=sel)) if keep(n)]
        added = 0
        for n in names:
            # first label wins: GPE queries run before LOC ones, so Bali stays GPE
            if n not in rows:
                rows[n] = (label, cls)
                added += 1
        print(f"{label:4} {cls:24} {len(names):6} names, {added:6} new")
        time.sleep(65)  # WDQS allows 1 request/minute during outages
    out.parent.mkdir(parents=True, exist_ok=True)
    with open(out, "w", encoding="utf8") as fh:
        fh.write(f"# Wikidata (CC0), queried {datetime.date.today().isoformat()} by scripts/build_gazetteer.py\n")
        fh.write("name\tlabel\tclass\n")
        for n in sorted(rows):
            fh.write(f"{n}\t{rows[n][0]}\t{rows[n][1]}\n")
    print(f"{len(rows)} names -> {out}")


if __name__ == "__main__":
    main(Path(sys.argv[1]))

"""Build the word list used by the clitic splitter in scripts/id_tokenizer.py.

Usage: python scripts/build_tokenizer_lexicon.py ASSETS_UD_DIR OUT_JSON

A word is in the lexicon if it should never be split:
1. every lowercased UD syntactic word in GSD train+dev and CSUI train
   (UD already split the clitics, so these are clitic-free words). The
   treebanks are not fully consistent (awalnya, utamanya appear both split and
   unsplit), so a word that ends in a clitic is kept only if it occurs unsplit
   more often than split;
2. every lemma (value) in spaCy's Indonesian lemma lookup table;
3. every key of that table, unless it is host + clitic with a known host
   (the table lists keabadiannya, mengabadikannya, ... as keys).
Test splits are never read.
"""

from __future__ import annotations

import gzip
import json
import os
import sys
from collections import Counter
from pathlib import Path

import spacy_lookups_data

sys.path.insert(0, str(Path(__file__).parent))
from common import read_conllu  # noqa: E402
from id_tokenizer import PARTICLES, PRONOUNS, PROCLITICS  # noqa: E402

CLITIC_TOKENS = {*PARTICLES, *PRONOUNS, *PROCLITICS, "nya"}


def main(ud: Path, out: Path) -> None:
    unsplit, split = Counter(), Counter()
    clitics = {*PARTICLES, *PRONOUNS}
    for name in ["id_gsd-ud-train.conllu", "id_gsd-ud-dev.conllu", "id_csui-ud-train.conllu"]:
        for s in read_conllu(ud / name):
            for i, w in enumerate(s.words):
                if w[:1].isalpha():
                    unsplit[w.lower()] += 1
                # host + clitic written as one surface word (no space between)
                if i + 1 < len(s.words) and s.words[i + 1].lower() in clitics and not s.spaces[i]:
                    split[(w + s.words[i + 1]).lower()] += 1
    ud_words = {w for w in unsplit
                if w not in CLITIC_TOKENS and not (w.endswith(tuple(clitics)) and split[w] >= unsplit[w])}

    table = json.load(gzip.open(Path(os.path.dirname(spacy_lookups_data.__file__)) / "data/id_lemma_lookup.json.gz"))
    lemmas = {v.lower() for v in table.values()}
    known = ud_words | lemmas
    known_or_key = known | {k.lower() for k in table}

    def is_clitic_form(w: str) -> bool:
        for c in (*PARTICLES, *PRONOUNS):
            if w.endswith(c) and w[: -len(c)] in known_or_key:
                return True
        for c in PROCLITICS:
            if w.startswith(c) and w[len(c):] in known:
                return True
        return False

    keys = {k.lower() for k in table}
    kept_keys = {k for k in keys if not is_clitic_form(k)}
    lexicon = ud_words | lemmas | kept_keys
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(sorted(lexicon), ensure_ascii=False))
    print(f"UD words {len(ud_words)}, lemmas {len(lemmas)}, table keys kept {len(kept_keys)}/{len(keys)} "
          f"-> lexicon {len(lexicon)} words -> {out}")


if __name__ == "__main__":
    main(Path(sys.argv[1]), Path(sys.argv[2]))

"""Convert the IDN Tagged Corpus to UD-style POS training data (tagger-only).

Usage: python scripts/convert_idn_pos.py ASSETS_DIR LEXICON_JSON OUT.spacy

Licence: CC BY-NC-SA 4.0. Only for the research-only pipeline; never commit
the raw corpus or this output.

Steps:
1. Drop sentences that are in any frozen test set or in UD train/dev (CSUI
   was built from the same corpus; its gold trees win).
2. Re-segment to UD words: "menurut-nya" -> menurut + nya; attached clitics
   split with the UD tokenizer's lexicon check. Sentences with tokens
   containing spaces ("laba bersih") are dropped: their parts have no POS, and
   spaCy turns POS-less tokens into an empty "_" label.
3. UPOS: for words seen >= 20 times in UD train with one dominant UPOS
   (>= 90%), that UPOS (keeps UD conventions, e.g. untuk = ADP in GSD); else the
   word table measured on CSUI-aligned sentences
   (mappings/generated/idn_upos_word_table.tsv), else the curated tag default
   (mappings/idn_to_upos.tsv). Clitics: nya/ku/mu -> PRON, lah/kah/pun -> PART.
4. FEATS: the most frequent UD features for (word, UPOS) in UD train, else for
   UPOS. Without features the morphologizer, which predicts POS and features
   as one label, would learn to drop them.
Heads and lemmas stay unset, so the parser and lemmatizer ignore these docs.
The mapping was measured on the CSUI-aligned sentences (dropped here), so its
quality is judged by whether UPOS improves on the frozen UD test sets.
"""

from __future__ import annotations

import collections
import re
import sys
from pathlib import Path

import spacy
from spacy.tokens import Doc, DocBin

sys.path.insert(0, str(Path(__file__).parent))
from common import read_column_file, read_conllu, sentence_key  # noqa: E402
from frozen import frozen_keys  # noqa: E402
from id_tokenizer import CliticSplitter  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
CLITIC_POS = {"nya": "PRON", "ku": "PRON", "mu": "PRON", "lah": "PART", "kah": "PART", "pun": "PART", "tah": "PART",
              "kau": "PRON"}
HYPHEN_CLITIC = re.compile(r"^(.+)-(nya|ku|mu|lah|kah|pun)$", re.I)


def load_tsv(path: Path, key_cols, val_col):
    out = {}
    for line in open(path, encoding="utf8"):
        if line.startswith("#") or not line.strip():
            continue
        parts = line.rstrip("\n").split("\t")
        if parts[0] in ("idn_tag",):
            continue
        out[tuple(parts[c] for c in key_cols) if len(key_cols) > 1 else parts[key_cols[0]]] = parts[val_col]
    return out


def main(assets: Path, lexicon: str, out: Path) -> None:
    import json

    defaults = load_tsv(ROOT / "mappings/idn_to_upos.tsv", [0], 1)
    words = load_tsv(ROOT / "mappings/generated/idn_upos_word_table.tsv", [0, 1], 2)
    splitter = CliticSplitter(set(json.loads(Path(lexicon).read_text(encoding="utf8"))))

    ud_upos = collections.defaultdict(collections.Counter)
    feats_wp = collections.defaultdict(collections.Counter)
    feats_p = collections.defaultdict(collections.Counter)
    ud_keys = set()
    for f in ["id_gsd-ud-train.conllu", "id_gsd-ud-dev.conllu", "id_csui-ud-train.conllu"]:
        for s in read_conllu(assets / "ud" / f):
            ud_keys.add(sentence_key(s.words))
            for w, u, ft in zip(s.words, s.upos, s.feats):
                ud_upos[w.lower()][u] += 1
                ft = "" if ft == "_" else ft
                feats_wp[(w.lower(), u)][ft] += 1
                feats_p[u][ft] += 1

    def feats(w: str, u: str) -> str:
        c = feats_wp.get((w.lower(), u)) or feats_p.get(u)
        return c.most_common(1)[0][0] if c else ""

    dominant = {}
    for w, c in ud_upos.items():
        top, n = c.most_common(1)[0]
        if sum(c.values()) >= 20 and n / sum(c.values()) >= 0.9:
            dominant[w] = top

    def upos(tag: str, w: str) -> str:
        if tag in ("Z", "SYM"):
            return defaults.get(tag, "")
        return dominant.get(w.lower()) or words.get((tag, w.lower())) or defaults.get(tag, "")

    frozen = frozen_keys()
    vocab = spacy.blank("id").vocab
    db = DocBin(store_user_data=False)
    dropped_frozen = dropped_ud = 0
    stats = collections.Counter()
    for s in read_column_file(assets / "pos/idn/Indonesian_Manually_Tagged_Corpus.tsv"):
        key = sentence_key(s.tokens)
        if key in frozen:
            dropped_frozen += 1
            continue
        if key in ud_keys:
            dropped_ud += 1
            continue
        if any(" " in tok for tok in s.tokens):
            stats["dropped_multiword_sentence"] += 1
            continue
        ws, sp, pos, morph = [], [], [], []
        for tok, tag in zip(s.tokens, s.tags):
            tag = tag.upper()
            if " " in tok:  # multi-word token: keep words, POS unknown
                parts = tok.split()
                ws += parts
                sp += [True] * len(parts)
                pos += [""] * len(parts)
                morph += [""] * len(parts)
                stats["multiword_parts"] += len(parts)
                continue
            m = HYPHEN_CLITIC.match(tok)
            if m and tag not in ("Z", "SYM"):
                pieces = [m.group(1), m.group(2)]
            elif tag in ("NNP", "FW", "Z", "SYM", "CD"):
                pieces = [tok]
            else:
                pieces = splitter.split(tok)
            host = pieces[0] if not pieces[0].lower() in ("ku", "kau") or len(pieces) == 1 else None
            for i, p in enumerate(pieces):
                if len(pieces) > 1 and p.lower() in CLITIC_POS and (i > 0 or p.lower() in ("ku", "kau")):
                    u = CLITIC_POS[p.lower()]
                    stats["clitic"] += 1
                else:
                    u = upos(tag, p)
                ws.append(p)
                sp.append(False)
                pos.append(u)
                morph.append(feats(p, u) if u else "")
            sp[-1] = True
            if host is None:
                stats["proclitic"] += 1
        sp[-1] = False
        doc = Doc(vocab, words=ws, spaces=sp, pos=pos, morphs=morph)
        db.add(doc)
        stats["tokens"] += len(ws)
        stats["missing_pos"] += sum(1 for p in pos if not p)
    out.parent.mkdir(parents=True, exist_ok=True)
    db.to_disk(out)
    print(f"{len(db)} sentences written ({dropped_frozen} dropped: frozen test; {dropped_ud} dropped: in UD train/dev); "
          f"{dict(stats)} -> {out}")


if __name__ == "__main__":
    main(Path(sys.argv[1]), sys.argv[2], Path(sys.argv[3]))

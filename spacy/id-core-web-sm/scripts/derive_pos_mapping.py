"""Derive an IDN-tagset -> UPOS mapping from sentences shared by the IDN Tagged
Corpus and UD Indonesian-CSUI *train* (CSUI was built from the same UI corpus).

Usage: python scripts/derive_pos_mapping.py ASSETS_DIR OUT_TSV

Tokens are aligned on letters and digits only: the IDN corpus drops quotes,
writes clitics as "menurut-nya" and has space-containing tokens ("laba bersih").
Punctuation-only tokens are skipped (Z -> PUNCT is unambiguous by definition). Only
one-to-one alignments are counted (an IDN token covering several UD words,
e.g. a clitic host + -nya, is counted separately as `multiword`).
The CSUI test split is never read, so the frozen test set stays untouched.
"""

from __future__ import annotations

import collections
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from common import read_column_file, read_conllu, sentence_key  # noqa: E402


def norm(t: str) -> str:
    return re.sub(r"[\W_]+", "", t.lower())


def char_spans(tokens):
    """Spans over the letters-and-digits-only string; punctuation-only tokens get empty spans."""
    spans, pos = [], 0
    for t in tokens:
        n = len(norm(t))
        spans.append((pos, pos + n))
        pos += n
    return spans


def main(assets: Path, out: Path) -> None:
    idn = {sentence_key(s.tokens): s for s in read_column_file(assets / "pos/idn/Indonesian_Manually_Tagged_Corpus.tsv")}
    ud = read_conllu(assets / "ud/id_csui-ud-train.conllu")
    pairs = collections.Counter()
    lex = collections.Counter()  # (tag, lowercased word, upos)
    multi = collections.Counter()
    matched = 0
    for u in ud:
        s = idn.get(sentence_key(u.words))
        if s is None:
            continue
        if "".join(map(norm, s.tokens)) != "".join(map(norm, u.words)):
            continue
        matched += 1
        uspans = char_spans(u.words)
        for (a, b), tag in zip(char_spans(s.tokens), s.tags):
            if a == b:  # punctuation-only token: no letters to align on
                continue
            covered = [i for i, (c, d) in enumerate(uspans) if c >= a and d <= b and c < d]
            exact = [i for i in covered if uspans[i] == (a, b)]
            if exact:
                pairs[(tag, u.upos[exact[0]])] += 1
                lex[(tag, u.words[exact[0]].lower(), u.upos[exact[0]])] += 1
            elif len(covered) > 1:
                multi[(tag, "+".join(u.upos[i] for i in covered))] += 1
    by_tag = collections.defaultdict(collections.Counter)
    for (tag, upos), n in pairs.items():
        by_tag[tag][upos] += n
    rows = ["idn_tag\tmajority_upos\tmajority_share\tcount\tdistribution\tmultiword_examples"]
    for tag, dist in sorted(by_tag.items(), key=lambda kv: -sum(kv[1].values())):
        total = sum(dist.values())
        top, n = dist.most_common(1)[0]
        mw = "; ".join(f"{k[1]}×{v}" for k, v in multi.most_common() if k[0] == tag)[:120]
        rows.append(f"{tag}\t{top}\t{n / total:.3f}\t{total}\t"
                    + ", ".join(f"{k}:{v}" for k, v in dist.most_common()) + f"\t{mw}")
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text("\n".join(rows) + "\n")

    # Word-level exceptions: (tag, word) pairs whose majority UPOS differs from
    # the tag's majority, seen at least 3 times with >= 70% agreement.
    tag_major = {t: d.most_common(1)[0][0] for t, d in by_tag.items()}
    by_word = collections.defaultdict(collections.Counter)
    for (tag, w, upos), n in lex.items():
        by_word[(tag, w)][upos] += n
    exc = ["idn_tag\tword\tupos\tshare\tcount"]
    for (tag, w), d in sorted(by_word.items(), key=lambda kv: (kv[0][0], -sum(kv[1].values()))):
        total = sum(d.values())
        top, n = d.most_common(1)[0]
        if top != tag_major[tag] and total >= 3 and n / total >= 0.7:
            exc.append(f"{tag}\t{w}\t{top}\t{n / total:.2f}\t{total}")
    # Full word table (any UPOS) for the IDN converter: majority >= 70%, seen >= 3 times.
    table = ["idn_tag\tword\tupos\tshare\tcount"]
    for (tag, w), d in sorted(by_word.items()):
        total = sum(d.values())
        top, n = d.most_common(1)[0]
        if total >= 3 and n / total >= 0.7:
            table.append(f"{tag}\t{w}\t{top}\t{n / total:.2f}\t{total}")
    out.with_name(out.stem.replace("_empirical", "") + "_word_table.tsv").write_text("\n".join(table) + "\n")
    exc_path = out.with_name(out.stem.replace("_empirical", "") + "_word_exceptions.tsv")
    exc_path.write_text("\n".join(exc) + "\n")
    print(f"\n{len(exc) - 1} word-level exceptions -> {exc_path}")
    print("\n".join(exc))
    print(f"Aligned {matched} sentences; {sum(pairs.values())} one-to-one tokens, {sum(multi.values())} multiword")
    print("\n".join(rows))


if __name__ == "__main__":
    main(Path(sys.argv[1]), Path(sys.argv[2]))

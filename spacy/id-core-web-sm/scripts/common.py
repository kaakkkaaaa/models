"""Readers shared by the conversion and inventory scripts.

Every source is read into a list of ``Sentence`` objects (tokens + one tag per
token). Tag interpretation (BIO vs IO, label names) lives in
``mappings/ner_label_map.yaml``; this module only parses files.
"""

from __future__ import annotations

import hashlib
import re
import unicodedata
from dataclasses import dataclass, field
from pathlib import Path


@dataclass
class Sentence:
    tokens: list[str]
    tags: list[str]
    meta: dict = field(default_factory=dict)


def read_column_file(path: Path, tag_col: int = -1) -> list[Sentence]:
    """Read token<TAB>...<TAB>tag files with blank-line sentence breaks.

    Handles the IndoNLU, IndoLEM, SINGGALANG and IDN Tagged Corpus formats.
    Lines such as ``<kalimat id=1>`` are skipped. Trailing whitespace in tags
    (present in goldstandard-0811.txt) is stripped. Lines without a tag column
    are kept with tag "O" and counted in ``meta['untagged']``.
    """
    sents: list[Sentence] = []
    toks: list[str] = []
    tags: list[str] = []
    untagged = 0
    with open(path, encoding="utf8") as fh:
        for raw in fh:
            line = raw.rstrip("\n").rstrip("\r")
            if line.startswith("<kalimat") or line.startswith("</kalimat"):
                continue
            if not line.strip():
                if toks:
                    sents.append(Sentence(toks, tags, {"untagged": untagged}))
                    toks, tags, untagged = [], [], 0
                continue
            parts = line.split("\t")
            token = parts[0].strip()
            if not token:
                continue
            if len(parts) < 2 or not parts[tag_col].strip():
                tag, untagged = "O", untagged + 1
            else:
                tag = parts[tag_col].strip()
            toks.append(token)
            tags.append(tag)
    if toks:
        sents.append(Sentence(toks, tags, {"untagged": untagged}))
    return sents


WIKIANN_LABELS = ["O", "B-PER", "I-PER", "B-ORG", "I-ORG", "B-LOC", "I-LOC"]


def read_wikiann(path: Path) -> list[Sentence]:
    import pyarrow.parquet as pq

    table = pq.read_table(path, columns=["tokens", "ner_tags"]).to_pydict()
    return [
        Sentence(list(toks), [WIKIANN_LABELS[t] for t in tags])
        for toks, tags in zip(table["tokens"], table["ner_tags"])
    ]


@dataclass
class UDSentence:
    sent_id: str
    text: str
    words: list[str]
    spaces: list[bool]
    upos: list[str]
    xpos: list[str]
    feats: list[str]
    lemmas: list[str]
    heads: list[int]
    deps: list[str]


def read_conllu(path: Path) -> list[UDSentence]:
    """Minimal CoNLL-U reader: syntactic words (not MWT surface forms) are tokens."""
    out: list[UDSentence] = []
    block: list[str] = []
    with open(path, encoding="utf8") as fh:
        content = fh.read()
    for chunk in content.split("\n\n"):
        lines = [l for l in chunk.split("\n") if l]
        if not lines:
            continue
        meta = {}
        rows = []
        for l in lines:
            if l.startswith("#"):
                if "=" in l:
                    k, v = l[1:].split("=", 1)
                    meta[k.strip()] = v.strip()
            else:
                rows.append(l.split("\t"))
        words, spaces, upos, xpos, feats, lemmas, heads, deps = ([] for _ in range(8))
        mwt_end, mwt_space = None, True
        for r in rows:
            if "." in r[0]:
                continue
            if "-" in r[0]:
                mwt_end = int(r[0].split("-")[1])
                mwt_space = "SpaceAfter=No" not in r[9]
                continue
            idx = int(r[0])
            words.append(r[1])
            lemmas.append(r[2])
            upos.append(r[3])
            xpos.append(r[4])
            feats.append(r[5])
            heads.append(int(r[6]) if r[6] != "_" else 0)
            deps.append(r[7])
            if mwt_end is not None:
                spaces.append(mwt_space if idx == mwt_end else False)
                if idx == mwt_end:
                    mwt_end = None
            else:
                spaces.append("SpaceAfter=No" not in r[9])
        out.append(
            UDSentence(meta.get("sent_id", ""), meta.get("text", ""), words, spaces, upos, xpos, feats, lemmas, heads, deps)
        )
    return out


def sentence_key(tokens_or_text) -> str:
    """Case- and whitespace-insensitive fingerprint for duplicate detection."""
    text = tokens_or_text if isinstance(tokens_or_text, str) else "".join(tokens_or_text)
    text = unicodedata.normalize("NFKC", text).lower()
    text = re.sub(r"[\W_]+", "", text)
    return hashlib.sha1(text.encode("utf8")).hexdigest()


# Punctuation that attaches to the previous / next token when rebuilding text
# from pre-tokenised sources. Only used to give spaCy natural-looking text; the
# gold token boundaries are kept exactly.
_NO_SPACE_BEFORE = set(",.;:!?)]}%'\"”’…")
_NO_SPACE_AFTER = set("([{“‘$")


def guess_spaces(tokens: list[str]) -> list[bool]:
    spaces = []
    for i, tok in enumerate(tokens):
        if i == len(tokens) - 1:
            spaces.append(False)
            continue
        nxt = tokens[i + 1]
        if tok in _NO_SPACE_AFTER or (len(nxt) == 1 and nxt in _NO_SPACE_BEFORE):
            spaces.append(False)
        else:
            spaces.append(True)
    return spaces


def tags_to_spans(tags: list[str], scheme: str) -> list[tuple[int, int, str]]:
    """Convert BIO or IO tags to (start, end_exclusive, label) token spans.

    IO (SINGGALANG, goldstandard-0811): a run of the same label is one span,
    so two adjacent entities of the same type are merged - a known limitation
    of the source format. Non-"O" IO tags have no prefix.
    BIO: an I- tag that does not continue a span of the same label starts a new
    one (lenient repair, counted by the caller if needed).
    """
    spans = []
    start, label = None, None
    for i, tag in enumerate(tags + ["O"]):
        if scheme == "IO":
            cur = None if tag == "O" else tag
            begins = cur is not None and cur != label
        else:
            if tag == "O":
                cur, begins = None, False
            else:
                prefix, cur = tag.split("-", 1)
                begins = prefix == "B" or cur != label
        if label is not None and (cur is None or begins):
            spans.append((start, i, label))
            start, label = None, None
        if cur is not None and (begins or label is None):
            start, label = i, cur
    return spans

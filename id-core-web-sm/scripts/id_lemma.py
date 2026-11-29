"""Lemma fallback for words the trained lemmatizer never saw, plus one lemma
casing convention.

Component `id_lemma_fallback`, placed after `trainable_lemmatizer`. Only
words whose lowercased form is not among the UD training forms are changed
(the trained lemmatizer is 97% right on seen words but ~83% on unseen ones,
on GSD dev):

1. PROPN: lemma = the word as written (no stripping).
2. The word is in spaCy's Indonesian lemma lookup table (spacy-lookups-data,
   MIT): use that lemma.
3. Full reduplication `X-X`: the lemma of `X`, by these same steps. A few
   lexicalised forms (`masing-masing`) that keep the whole form in training
   are left alone.
4. VERB only: affix stripping (prefixes meN-/peN- with nasal assimilation,
   ber-, ter-, di-, ke-, se-, per-; suffixes -kan, -an, -i; particles
   -lah/-kah/-pun; confixes such as ke-...-an), accepted only if the stripped
   root is a known root: a UD training lemma or a lemma value of the lookup
   table. The candidate that strips least wins. On GSD dev the stripper beat
   the model on unseen verbs (41 vs 37 of 51) but lost on nouns and
   adjectives (6 vs 17), where UD often keeps derived forms (keterampilan).
5. Otherwise the trained lemmatizer's prediction stays.

Casing (UD/spaCy convention, applied to every token): PROPN lemmas keep the
form's case when the lemma is the form; SYM and X lemmas are left as they are;
all other lemmas are lowercased. Note that UD Indonesian-GSD lowercases all
lemmas, while CSUI keeps the form's case (docs/09-lemmatizer.md).

Data (seen forms, roots, lookup table, reduplication exceptions) is built by
scripts/build_lemma_data.py and saved with the pipeline.
"""

from __future__ import annotations

import json
from pathlib import Path

from spacy.language import Language
from spacy.tokens import Doc
from spacy.util import ensure_path

VOWELS = set("aeiou")
KEEP_CASE = {"SYM", "X"}


class AffixStripper:
    """Rule-based Indonesian stemmer validated against a root list."""

    PARTICLES = ("lah", "kah", "tah", "pun")
    POSSESSIVES = ("nya", "ku", "mu")
    SUFFIXES = ("kan", "an", "i")

    def __init__(self, roots: set[str]):
        self.roots = roots

    def _prefix_options(self, w: str) -> list[str]:
        """Stems left after removing one prefix (with nasal restoration)."""
        out = []
        for p in ("di", "ke", "se"):
            if w.startswith(p) and len(w) > len(p) + 2:
                out.append(w[len(p):])
        for p, alts in (("ber", ("ber", "be", "bel")), ("ter", ("ter", "te")), ("per", ("per", "pe", "pel"))):
            for a in alts:
                if w.startswith(a) and len(w) > len(a) + 2:
                    out.append(w[len(a):])
        for base in ("me", "pe"):
            if not w.startswith(base) or len(w) < len(base) + 3:
                continue
            rest = w[len(base):]
            if rest.startswith("ng"):
                r = rest[2:]
                out += [r, "k" + r] if r[:1] in VOWELS else [r]          # mengambil, mengirim->kirim
            elif rest.startswith("ny"):
                out.append("s" + rest[2:])                              # menyapu -> sapu
            elif rest.startswith("m"):
                r = rest[1:]
                out += [r, "p" + r] if r[:1] in VOWELS else [r]          # membeli, memukul -> pukul
            elif rest.startswith("n"):
                r = rest[1:]
                out += [r, "t" + r] if r[:1] in VOWELS else [r]          # mendengar, menulis -> tulis
            elif rest[:1] in "lrwy":
                out.append(rest)                                        # melihat, merasa
        return out

    def candidates(self, w: str) -> list[str]:
        stems = {w}
        for part in self.PARTICLES + self.POSSESSIVES:
            for s in list(stems):
                if s.endswith(part) and len(s) > len(part) + 2:
                    stems.add(s[: -len(part)])
        for s in list(stems):
            for suf in self.SUFFIXES:
                if s.endswith(suf) and len(s) > len(suf) + 2:
                    stems.add(s[: -len(suf)])
        frontier = set(stems)
        for _ in range(2):                                              # at most two prefixes: memper-, diper-, keber-
            nxt = set()
            for s in frontier:
                for t in self._prefix_options(s):
                    nxt.add(t)
                    for suf in self.SUFFIXES:                          # confixes: ke-...-an, per-...-an
                        if t.endswith(suf) and len(t) > len(suf) + 2:
                            nxt.add(t[: -len(suf)])
            stems |= nxt
            frontier = nxt
        return sorted(stems, key=lambda s: (-len(s), s))

    def stem(self, w: str) -> str | None:
        for c in self.candidates(w):
            if c != w and c in self.roots and len(c) >= 3:
                return c
        return None


class LemmaFallback:
    def __init__(self, nlp: Language, name: str = "id_lemma_fallback"):
        self.name = name
        self.seen: set[str] = set()
        self.lookup: dict[str, str] = {}
        self.redup_keep: set[str] = set()
        self.stripper = AffixStripper(set())
        self.counts = {"propn": 0, "lookup": 0, "redup": 0, "stripped": 0}

    def _base_lemma(self, w: str) -> str | None:
        if w in self.lookup:
            return self.lookup[w]
        return self.stripper.stem(w)

    def __call__(self, doc: Doc) -> Doc:
        for t in doc:
            low = t.text.lower()
            if t.pos_ not in ("PUNCT", "SYM", "NUM", "X") and low not in self.seen and t.text.strip():
                if t.pos_ == "PROPN":
                    t.lemma_ = t.text
                    self.counts["propn"] += 1
                elif low in self.lookup:
                    t.lemma_ = self.lookup[low]
                    self.counts["lookup"] += 1
                elif "-" in low and low.count("-") == 1 and low.split("-")[0] == low.split("-")[1] and low not in self.redup_keep:
                    half = low.split("-")[0]
                    t.lemma_ = self._base_lemma(half) or half
                    self.counts["redup"] += 1
                elif t.pos_ == "VERB":
                    s = self.stripper.stem(low)
                    if s:
                        t.lemma_ = s
                        self.counts["stripped"] += 1
            # one casing convention (UD/spaCy style)
            if t.pos_ == "PROPN":
                if t.lemma_.lower() == low:
                    t.lemma_ = t.text
            elif t.pos_ not in KEEP_CASE:
                t.lemma_ = t.lemma_.lower()
        return doc

    # --- data -----------------------------------------------------------------
    def set_data(self, data: dict) -> None:
        self.seen = set(data["seen"])
        self.lookup = dict(data["lookup"])
        self.redup_keep = set(data["redup_keep"])
        self.stripper = AffixStripper(set(data["roots"]))

    def get_data(self) -> dict:
        return {"seen": sorted(self.seen), "lookup": self.lookup, "redup_keep": sorted(self.redup_keep),
                "roots": sorted(self.stripper.roots)}

    def initialize(self, get_examples=None, *, nlp=None, data_path: str | None = None):
        if data_path:
            self.set_data(json.loads(Path(data_path).read_text(encoding="utf8")))

    def to_bytes(self, *, exclude=tuple()):
        return json.dumps(self.get_data(), ensure_ascii=False).encode("utf8")

    def from_bytes(self, data, *, exclude=tuple()):
        self.set_data(json.loads(data.decode("utf8")))
        return self

    def to_disk(self, path, *, exclude=tuple()):
        path = ensure_path(path)
        path.mkdir(parents=True, exist_ok=True)
        (path / "lemma_data.json").write_bytes(self.to_bytes())

    def from_disk(self, path, *, exclude=tuple()):
        return self.from_bytes((ensure_path(path) / "lemma_data.json").read_bytes())


@Language.factory("id_lemma_fallback")
def make_lemma_fallback(nlp: Language, name: str):
    return LemmaFallback(nlp, name)

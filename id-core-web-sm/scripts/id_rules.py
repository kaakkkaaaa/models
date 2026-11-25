"""Rule-based Indonesian entities: DATE, TIME, MONEY, PERCENT, QUANTITY,
ORDINAL, CARDINAL and LAW, following docs/03-ner-guideline.md.

Pipeline component `id_rule_ner`. It adds entities that do not overlap any
existing entity, so it can run after a statistical `ner` without overriding
PERSON/ORG/... predictions. Overlapping rule matches are resolved by length,
then by label priority (LAW > MONEY > PERCENT > QUANTITY > DATE > TIME >
ORDINAL > CARDINAL).

Register with `--code scripts/id_rules.py` (or import this module).
"""

from __future__ import annotations

import re

from spacy.language import Language
from spacy.matcher import Matcher
from spacy.tokens import Doc, Span
from spacy.util import filter_spans

# --- Lexicon ----------------------------------------------------------------
UNITS_WORDS = ["nol", "satu", "dua", "tiga", "empat", "lima", "enam", "tujuh", "delapan", "sembilan",
               "sepuluh", "sebelas", "seratus", "seribu", "sejuta", "semiliar", "setengah", "separuh"]
SCALE_WORDS = ["belas", "puluh", "ratus", "ribu", "juta", "miliar", "milyar", "triliun"]
APPROX_WORDS = ["puluhan", "ratusan", "ribuan", "jutaan", "miliaran", "belasan", "triliunan"]
NUMBER_WORDS = UNITS_WORDS + SCALE_WORDS
SCALE = ["ribu", "juta", "miliar", "milyar", "triliun", "rb", "jt", "m", "t"]

CURRENCY_BEFORE = ["rp", "idr", "us$", "usd", "$", "€", "£", "¥", "s$", "rm", "sgd", "eur"]
CURRENCY_AFTER = ["rupiah", "dolar", "dollar", "euro", "yen", "ringgit", "franc", "francs", "won", "yuan",
                  "pound", "poundsterling", "riyal", "rupee", "baht", "peso"]
UNITS = ["km", "kilometer", "m", "meter", "cm", "sentimeter", "mm", "milimeter", "kg", "kilogram", "gram", "gr",
         "ton", "kuintal", "liter", "ml", "mililiter", "hektare", "hektar", "ha", "mil", "inci", "kaki", "are",
         "km2", "m2", "m3", "mw", "megawatt", "kw", "kilowatt", "kwh", "gw", "watt", "volt", "barel", "kl", "derajat",
         "knot", "mph", "km/jam", "sr", "gb", "mb", "tb", "kalori", "kkal"]
MONTHS = ["januari", "februari", "pebruari", "maret", "april", "mei", "juni", "juli", "agustus", "september",
          "oktober", "november", "nopember", "desember", "jan", "feb", "mar", "apr", "jun", "jul", "agu", "agt",
          "ags", "sep", "sept", "okt", "nov", "nop", "des"]
DAYS = ["senin", "selasa", "rabu", "kamis", "jumat", "jum'at", "sabtu", "minggu", "ahad"]
HOLIDAYS = [["lebaran"], ["idul", "fitri"], ["idulfitri"], ["idul", "adha"], ["iduladha"], ["natal"],
            ["imlek"], ["nyepi"], ["waisak"], ["ramadan"], ["ramadhan"], ["tahun", "baru"], ["paskah"],
            ["maulid", "nabi"], ["isra", "miraj"], ["isra", "mi'raj"], ["hari", "kemerdekaan"]]
DATE_UNITS = ["hari", "pekan", "minggu", "bulan", "tahun", "abad", "dekade", "windu", "semester", "kuartal",
              "triwulan", "caturwulan"]
RELATIVE = ["lalu", "depan", "ini", "kemarin", "mendatang", "silam", "sebelumnya", "berikutnya"]
TIME_UNITS = ["jam", "menit", "detik"]
TIME_OF_DAY = ["pagi", "siang", "sore", "malam", "petang", "subuh"]
TIMEZONES = ["wib", "wita", "wit", "gmt", "utc"]
ORDINAL_WORDS = ["pertama", "kedua", "ketiga", "keempat", "kelima", "keenam", "ketujuh", "kedelapan",
                 "kesembilan", "kesepuluh", "kesebelas", "keseratus", "keseribu", "terakhir_"]  # terakhir excluded
LAW_HEADS = ["uu", "undang-undang", "pp", "perpres", "perppu", "perpu", "permen", "perda", "keppres", "kepres",
             "inpres", "perma", "pergub", "perwali", "perbup", "permendagri", "permenkeu", "permendikbud",
             "permenkes", "perkap", "perkapolri", "pojk", "peraturan", "keputusan", "instruksi", "qanun", "tap",
             "ketetapan", "surat", "se"]
LAW_FIXED = [["uud", "1945"], ["uud", "nri", "1945"], ["undang-undang", "dasar", "1945"], ["kuhp"], ["kuhap"],
             ["kuh", "perdata"], ["kuhperdata"], ["kuhd"]]

LABEL_PRIORITY = ["LAW", "MONEY", "PERCENT", "QUANTITY", "DATE", "TIME", "ORDINAL", "CARDINAL"]

DIGITS = {"TEXT": {"REGEX": r"^\d+([.,]\d+)*([.,]\d+)?$"}}
DIGIT_RANGE = {"TEXT": {"REGEX": r"^\d+([.,]\d+)*-\d+([.,]\d+)*$"}}
NUMWORD = {"LOWER": {"IN": NUMBER_WORDS}}
YEAR = {"TEXT": {"REGEX": r"^(1[5-9]\d\d|20\d\d)$"}}
YEAR_RANGE = {"TEXT": {"REGEX": r"^(1[5-9]\d\d|20\d\d)-(1[5-9]\d\d|20\d\d|\d\d)$"}}
DECADE = {"TEXT": {"REGEX": r"^(1[5-9]\d0|20\d0)-an$"}}
DAY_NUM = {"TEXT": {"REGEX": r"^([1-9]|[12]\d|3[01])$"}}
DAY_RANGE = {"TEXT": {"REGEX": r"^([1-9]|[12]\d|3[01])-([1-9]|[12]\d|3[01])$"}}
CLOCK = {"TEXT": {"REGEX": r"^([01]?\d|2[0-4])[.:][0-5]\d$"}}
ORD_DIGIT = {"TEXT": {"REGEX": r"^(ke-\d+|Ke-\d+)$"}}


def _num(op="+"):
    """A number: digits, digit range, or a run of number words."""
    return [[DIGITS], [DIGIT_RANGE], [{"LOWER": {"IN": NUMBER_WORDS}, "OP": "+"}],
            [DIGITS, {"LOWER": {"IN": SCALE_WORDS}, "OP": "+"}]]


def _patterns() -> list[tuple[str, list, int, int]]:
    """(label, token pattern, trim_left, trim_right). Trimmed tokens are context only."""
    P: list[tuple[str, list, int, int]] = []
    scale_opt = {"LOWER": {"IN": SCALE}, "OP": "?"}
    nums = _num()

    # MONEY
    for n in nums:
        P.append(("MONEY", [{"LOWER": {"IN": CURRENCY_BEFORE}}, {"ORTH": ".", "OP": "?"}] + n + [scale_opt], 0, 0))
        P.append(("MONEY", [{"LOWER": "us"}, {"ORTH": "$"}] + n + [scale_opt], 0, 0))
        P.append(("MONEY", n + [scale_opt, {"LOWER": {"IN": CURRENCY_AFTER}}], 0, 0))
        P.append(("MONEY", n + [scale_opt, {"LOWER": {"IN": ["dolar", "dollar"]}}, {"LOWER": {"IN": ["as", "amerika", "singapura", "australia"]}}], 0, 0))
    # PERCENT
    for n in nums:
        P.append(("PERCENT", n + [{"LOWER": {"IN": ["persen", "%", "prosen", "persennya"]}}], 0, 0))
    P.append(("PERCENT", [{"LOWER": {"IN": ["setengah", "separuh"]}}, {"LOWER": "persen"}], 0, 0))
    # QUANTITY
    for n in nums:
        P.append(("QUANTITY", n + [scale_opt, {"LOWER": {"IN": UNITS}}], 0, 0))
        P.append(("QUANTITY", n + [{"LOWER": "derajat"}, {"LOWER": {"IN": ["celsius", "celcius", "fahrenheit", "c", "f"]}}], 0, 0))
        P.append(("QUANTITY", n + [{"LOWER": "skala"}, {"LOWER": "richter"}], 0, 0))
    # DATE
    months = {"LOWER": {"IN": MONTHS}}
    P += [
        ("DATE", [{"LOWER": {"IN": DAYS}}, {"ORTH": ",", "OP": "?"}, DAY_NUM, months, YEAR], 0, 0),
        ("DATE", [{"LOWER": {"IN": DAYS}}, {"ORTH": ",", "OP": "?"}, DAY_NUM, months], 0, 0),
        ("DATE", [{"LOWER": {"IN": DAYS}}, {"ORTH": "("}, DAY_NUM, {"ORTH": "/"}, {"TEXT": {"REGEX": r"^\d{1,2}$"}},
                  {"ORTH": "/", "OP": "?"}, {"TEXT": {"REGEX": r"^\d{2,4}$"}, "OP": "?"}, {"ORTH": ")"}], 0, 0),
        ("DATE", [{"LOWER": {"IN": DAYS}}, {"LOWER": {"IN": ["lalu", "depan", "ini", "kemarin", "pagi", "siang", "sore", "malam"]}, "OP": "?"}], 0, 0),
        ("DATE", [{"LOWER": "tanggal", "OP": "?"}, DAY_NUM, months, YEAR], 0, 0),
        ("DATE", [{"LOWER": "tanggal", "OP": "?"}, DAY_NUM, months], 0, 0),
        ("DATE", [{"LOWER": "tanggal", "OP": "?"}, DAY_RANGE, months, YEAR], 0, 0),
        ("DATE", [{"LOWER": "tanggal", "OP": "?"}, DAY_RANGE, months], 0, 0),
        ("DATE", [{"LOWER": {"IN": ["bulan", "awal", "akhir", "pertengahan"]}, "OP": "?"}, months, YEAR], 0, 0),
        ("DATE", [{"LOWER": "bulan"}, months], 0, 0),
        # Bare month names, optionally relative; full names only (not "Mar", "Des")
        ("DATE", [{"LOWER": {"IN": ["awal", "akhir", "pertengahan"]}, "OP": "?"},
                  {"LOWER": {"IN": [m for m in MONTHS if len(m) > 3 and m != "sept"]}},
                  {"LOWER": {"IN": ["lalu", "depan", "ini", "mendatang", "silam"]}, "OP": "?"}], 0, 0),
        # Bracketed day/month as used in news datelines: (22/3), (9/2/2014)
        ("DATE", [{"ORTH": "("}, DAY_NUM, {"ORTH": "/"}, {"TEXT": {"REGEX": r"^(1[0-2]|0?[1-9])$"}},
                  {"ORTH": "/", "OP": "?"}, {"TEXT": {"REGEX": r"^\d{2,4}$"}, "OP": "?"}, {"ORTH": ")"}], 0, 0),
        # Years before/after the common era
        ("DATE", [{"LOWER": "tahun", "OP": "?"}, {"TEXT": {"REGEX": r"^\d{1,4}(-\d{1,4})?$"}},
                  {"ORTH": "-", "OP": "?"}, {"TEXT": {"REGEX": r"^\d{1,4}$"}, "OP": "?"},
                  {"LOWER": {"IN": ["sm", "masehi", "m"]}}], 0, 0),
        ("DATE", [{"LOWER": "tahun", "OP": "?"}, {"TEXT": {"REGEX": r"^\d{1,4}$"}}, {"ORTH": "-", "OP": "?"},
                  {"TEXT": {"REGEX": r"^\d{1,4}$"}, "OP": "?"}, {"LOWER": "sebelum"}, {"LOWER": "masehi"}], 0, 0),
        ("DATE", [{"LOWER": "tahun", "OP": "?"}, YEAR], 0, 0),
        ("DATE", [{"LOWER": "tahun", "OP": "?"}, YEAR_RANGE], 0, 0),
        ("DATE", [{"LOWER": "tahun", "OP": "?"}, DECADE], 0, 0),
        ("DATE", [{"LOWER": {"IN": ["awal", "akhir", "pertengahan"]}}, {"LOWER": "tahun"}, YEAR], 0, 0),
        ("DATE", [{"LOWER": {"IN": ["abad"]}}, {"TEXT": {"REGEX": r"^(ke-\d+|[IVXL]+|\d+)$"}}], 0, 0),
        ("DATE", [DAY_NUM, {"ORTH": "/"}, {"TEXT": {"REGEX": r"^(1[0-2]|0?[1-9])$"}}, {"ORTH": "/"}, {"TEXT": {"REGEX": r"^\d{2,4}$"}}], 0, 0),
        ("DATE", [{"LOWER": {"IN": ["kemarin", "besok", "lusa", "kemarin-kemarin"]}}], 0, 0),
        ("DATE", [{"LOWER": "hari"}, {"LOWER": {"IN": ["ini", "kemarin", "esok", "raya"]}}], 0, 0),
        ("DATE", [{"LOWER": {"IN": ["tahun", "bulan", "pekan", "minggu", "abad", "dekade", "kuartal", "triwulan", "semester"]}},
                  {"LOWER": {"IN": ["lalu", "depan", "ini", "mendatang", "silam"]}}], 0, 0),
        ("DATE", [{"LOWER": "akhir"}, {"LOWER": "pekan"}], 0, 0),
        ("DATE", [{"LOWER": {"IN": ["awal", "akhir", "pertengahan"]}}, {"LOWER": {"IN": ["tahun", "bulan", "pekan"]}},
                  {"LOWER": {"IN": ["ini", "lalu", "depan"]}}], 0, 0),
    ]
    for n in nums:
        P.append(("DATE", n + [{"LOWER": {"IN": DATE_UNITS}}, {"LOWER": {"IN": ["lalu", "silam", "terakhir", "mendatang", "ke", "kemudian"]}, "OP": "?"}], 0, 0))
    for h in HOLIDAYS:
        P.append(("DATE", [{"LOWER": w} for w in h], 0, 0))
    P.append(("DATE", [{"LOWER": "bulan"}, {"LOWER": {"IN": ["ramadan", "ramadhan", "puasa", "suci"]}}], 0, 0))
    # TIME
    P += [
        ("TIME", [{"LOWER": {"IN": ["pukul", "jam"]}}, CLOCK, {"LOWER": {"IN": TIMEZONES}, "OP": "?"}], 0, 0),
        ("TIME", [{"LOWER": {"IN": ["pukul", "jam"]}}, {"TEXT": {"REGEX": r"^([01]?\d|2[0-4])$"}},
                  {"LOWER": {"IN": TIME_OF_DAY + ["dini"]}, "OP": "?"}, {"LOWER": {"IN": TIMEZONES}, "OP": "?"}], 0, 0),
        ("TIME", [CLOCK, {"LOWER": {"IN": TIMEZONES}}], 0, 0),
        ("TIME", [CLOCK, {"ORTH": "-"}, CLOCK, {"LOWER": {"IN": TIMEZONES}, "OP": "?"}], 0, 0),
        ("TIME", [{"LOWER": {"IN": TIME_OF_DAY}}, {"LOWER": {"IN": ["ini", "tadi", "nanti", "itu", "hari"]}}], 0, 0),
        ("TIME", [{"LOWER": {"IN": ["tadi", "nanti", "kemarin", "semalam", "besok"]}}, {"LOWER": {"IN": TIME_OF_DAY}}], 0, 0),
        ("TIME", [{"LOWER": "dini"}, {"LOWER": "hari"}], 0, 0),
        ("TIME", [{"LOWER": "semalam"}], 0, 0),
    ]
    for n in nums:
        P.append(("TIME", n + [{"LOWER": {"IN": TIME_UNITS}}], 0, 0))
    # ORDINAL
    P += [
        ("ORDINAL", [{"LOWER": {"IN": [w for w in ORDINAL_WORDS if not w.endswith("_")]}}], 0, 0),
        ("ORDINAL", [ORD_DIGIT], 0, 0),
        ("ORDINAL", [{"LOWER": "ke"}, {"ORTH": "-"}, {"TEXT": {"REGEX": r"^\d+$"}}], 0, 0),
        ("ORDINAL", [{"LOWER": {"IN": ["kedua", "ketiga", "keempat", "kelima"]}}, {"LOWER": {"IN": ["belas", "puluh"]}}], 0, 0),
    ]
    # CARDINAL (lowest priority; anything numeric left over)
    P += [
        ("CARDINAL", [DIGITS, {"LOWER": {"IN": SCALE_WORDS}, "OP": "*"}], 0, 0),
        ("CARDINAL", [DIGIT_RANGE], 0, 0),
        ("CARDINAL", [{"LOWER": {"IN": NUMBER_WORDS}, "OP": "+"}], 0, 0),
        ("CARDINAL", [{"LOWER": {"IN": APPROX_WORDS}}], 0, 0),
    ]
    # LAW
    num_id = {"TEXT": {"REGEX": r"^\d+[A-Za-z]?(/\d+)*$"}}
    title_tok = {"IS_TITLE": True, "OP": "+"}
    for head in [[{"LOWER": {"IN": LAW_HEADS}}], [{"LOWER": "peraturan"}, {"LOWER": {"IN": ["pemerintah", "presiden", "daerah", "menteri", "bank", "mahkamah"]}}, {"IS_TITLE": True, "OP": "*"}]]:
        base = head + [{"IS_UPPER": True, "OP": "?"}, {"LOWER": {"IN": ["nomor", "no", "nomer"]}, "OP": "?"},
                       {"ORTH": ".", "OP": "?"}, num_id]
        P.append(("LAW", base, 0, 0))
        P.append(("LAW", base + [{"LOWER": "tahun"}, YEAR], 0, 0))
        P.append(("LAW", base + [{"ORTH": "/"}, YEAR], 0, 0))
        P.append(("LAW", base + [{"LOWER": "tahun"}, YEAR, {"LOWER": "tentang"}, title_tok,
                                 {"LOWER": {"IN": ["dan", "atas", "di", "pada", "terhadap"]}, "OP": "?"}, {"IS_TITLE": True, "OP": "*"}], 0, 0))
    P.append(("LAW", [{"LOWER": {"IN": ["uu", "undang-undang"]}}, {"IS_UPPER": True, "LENGTH": {">=": 2}}], 0, 0))
    P.append(("LAW", [{"LOWER": {"IN": ["uu", "undang-undang"]}}, {"IS_TITLE": True, "OP": "+"}], 0, 0))
    for f in LAW_FIXED:
        P.append(("LAW", [{"LOWER": w} for w in f], 0, 0))
    return P


class RuleNER:
    def __init__(self, nlp: Language, name: str = "id_rule_ner", overwrite: bool = False):
        self.name = name
        self.overwrite = overwrite
        self.matcher = Matcher(nlp.vocab, validate=True)
        self.meta: dict[str, tuple[str, int, int]] = {}
        for i, (label, pat, tl, tr) in enumerate(_patterns()):
            key = f"{label}_{i}"
            self.meta[key] = (label, tl, tr)
            self.matcher.add(key, [pat])

    def find(self, doc: Doc) -> list[Span]:
        cands = []
        for match_id, start, end in self.matcher(doc):
            label, tl, tr = self.meta[doc.vocab.strings[match_id]]
            s, e = start + tl, end - tr
            if e > s:
                cands.append(Span(doc, s, e, label=label))
        # Longest first, then label priority; filter_spans keeps the first of overlapping spans
        cands.sort(key=lambda sp: (-(sp.end - sp.start), LABEL_PRIORITY.index(sp.label_), sp.start))
        return filter_spans(cands)

    def __call__(self, doc: Doc) -> Doc:
        found = self.find(doc)
        existing = [] if self.overwrite else list(doc.ents)
        taken = set()
        for e in existing:
            taken.update(range(e.start, e.end))
        new = [s for s in found if not taken.intersection(range(s.start, s.end))]
        doc.ents = filter_spans(existing + new)
        return doc


@Language.factory("id_rule_ner", default_config={"overwrite": False})
def make_rule_ner(nlp: Language, name: str, overwrite: bool):
    return RuleNER(nlp, name, overwrite)

"""Checks for scripts/id_rules.py, using examples from docs/03-ner-guideline.md.

Usage: python scripts/test_rules.py [LEXICON_JSON]
Exits non-zero if any case fails. Runs on the UD-style tokenizer when a
lexicon is given (the pipeline's real tokenization), else spaCy's default.
"""

from __future__ import annotations

import sys
from pathlib import Path

import spacy

sys.path.insert(0, str(Path(__file__).parent))
import id_rules  # noqa: E402,F401  (registers the factory)

CASES = [
    ("Ia lahir pada 17 Agustus 1945 di Blitar.", [("17 Agustus 1945", "DATE")]),
    ("Rapat digelar Senin (24/8/2014) di Jakarta.", [("Senin (24/8/2014)", "DATE")]),
    ("Kata Tjahjo, Jumat lalu (10/2/2017).", [("Jumat lalu", "DATE"), ("10/2/2017", "DATE")]),
    ("Pada tahun 2014 harga naik.", [("tahun 2014", "DATE")]),
    ("Periode 2014-2019 sudah berakhir.", [("2014-2019", "DATE")]),
    ("Musik tahun 1990-an sangat populer.", [("tahun 1990-an", "DATE")]),
    ("Ia datang kemarin dan pergi pekan depan.", [("kemarin", "DATE"), ("pekan depan", "DATE")]),
    ("Saat Lebaran banyak orang mudik.", [("Lebaran", "DATE")]),
    ("Acara dimulai pukul 10.00 WIB.", [("pukul 10.00 WIB", "TIME")]),
    ("Gempa terjadi dini hari tadi.", [("dini hari", "TIME")]),
    ("Perjalanan memakan waktu dua jam.", [("dua jam", "TIME")]),
    ("Inflasi naik 5 persen tahun ini.", [("5 persen", "PERCENT"), ("tahun ini", "DATE")]),
    ("Suku bunga turun 0,25% bulan lalu.", [("0,25%", "PERCENT"), ("bulan lalu", "DATE")]),
    ("Ia membayar Rp 5 juta.", [("Rp 5 juta", "MONEY")]),
    ("Harganya Rp5 juta per unit.", [("Rp5 juta", "MONEY")]),
    ("Investasi senilai US$ 10 miliar masuk.", [("US$ 10 miliar", "MONEY")]),
    ("Biayanya 500 ribu rupiah.", [("500 ribu rupiah", "MONEY")]),
    ("Jaraknya 5 km dari pusat kota.", [("5 km", "QUANTITY")]),
    ("Lahan seluas 2.000 hektare terbakar.", [("2.000 hektare", "QUANTITY")]),
    ("Suhu mencapai 40 derajat Celsius.", [("40 derajat Celsius", "QUANTITY")]),
    ("Ini adalah kunjungan pertama ke Bali.", [("pertama", "ORDINAL")]),
    ("Ia finis di posisi ke-3.", [("ke-3", "ORDINAL")]),
    ("Sebanyak dua orang tewas.", [("dua", "CARDINAL")]),
    ("Ada 12 kota yang terdampak.", [("12", "CARDINAL")]),
    ("Ratusan warga berkumpul.", [("Ratusan", "CARDINAL")]),
    ("Ia dijerat UU No. 11 Tahun 2008 tentang Informasi dan Transaksi Elektronik.",
     [("UU No. 11 Tahun 2008 tentang Informasi dan Transaksi Elektronik", "LAW")]),
    ("Kasus itu terkait UU ITE.", [("UU ITE", "LAW")]),
    ("Hal itu diatur dalam UUD 1945 dan KUHP.", [("UUD 1945", "LAW"), ("KUHP", "LAW")]),
    ("Aturan tercantum dalam Perpres No. 54/2018.", [("Perpres No. 54/2018", "LAW")]),
    ("Joko Widodo meresmikan jalan tol.", []),
    # Phase 2 labels
    ("Ia fasih berbahasa Inggris dan bahasa Jawa.", [("Inggris", "LANGUAGE"), ("Jawa", "LANGUAGE")]),
    ("Pelajaran bahasa Indonesia dimulai pukul 07.00 WIB.", [("Indonesia", "LANGUAGE"), ("pukul 07.00 WIB", "TIME")]),
    ("Suku Batak dan warga Tionghoa merayakan bersama.", [("Batak", "NORP"), ("Tionghoa", "NORP")]),
    ("Umat Muslim menjalankan ibadah.", [("Muslim", "NORP")]),
    ("Warga Desa Sukamaju mengungsi.", []),
    ("Indonesia lolos ke Piala Dunia 2026.", [("Piala Dunia 2026", "EVENT")]),
    ("Atlet bersiap menghadapi Asian Games 2018.", [("Asian Games 2018", "EVENT")]),
    ("Ia kalah pada Pilkada DKI 2017.", [("Pilkada DKI 2017", "EVENT")]),
    ("Kota itu hancur saat Perang Dunia II.", [("Perang Dunia II", "EVENT")]),
    ("Ia membintangi film Laskar Pelangi.", [("Laskar Pelangi", "WORK_OF_ART")]),
    ('Lagu "Indonesia Raya" dinyanyikan bersama.', [("Indonesia Raya", "WORK_OF_ART")]),
    ("Ia suka film Indonesia.", []),
]

# conventions="v0.2" (guideline v0.2, D1/D14/D15); the v0.1 cases above must still pass unchanged
CASES_V02 = [
    ("Harga naik sekitar Rp 9.000 per kilogram.", [("sekitar Rp 9.000", "MONEY")]),
    ("Sahamnya turun lebih dari 20 persen.", [("lebih dari 20 persen", "PERCENT")]),
    ("Pertumbuhan minus 1,2 persen tercatat.", [("minus 1,2 persen", "PERCENT")]),
    ("Kebun itu menghasilkan setidaknya 300 ton gula.", [("setidaknya 300 ton", "QUANTITY")]),
    ("Pabrik dibuka 14 Maret 2007 lalu.", [("14 Maret 2007 lalu", "DATE")]),
    ("Pameran berlangsung 4 Desember 2009 hingga 11 Januari 2010.", [("4 Desember 2009 hingga 11 Januari 2010", "DATE")]),
    ("Rapat digelar Selasa pagi di kantor.", [("Selasa pagi", "TIME")]),
    ("Data hingga 2009 tersedia.", [("2009", "DATE")]),
    ("Ia lahir pada 17 Agustus 1945 di Blitar.", [("17 Agustus 1945", "DATE")]),
]


def main(lexicon: str | None) -> None:
    nlp = spacy.blank("id")
    if lexicon:
        from id_tokenizer import IndonesianUDTokenizer

        nlp.tokenizer = IndonesianUDTokenizer(nlp)
        nlp.tokenizer.initialize(lexicon_path=lexicon)
    fails = total = 0
    for conv, cases in [("v0.1", CASES), ("v0.2", CASES_V02)]:
        if "id_rule_ner" in nlp.pipe_names:
            nlp.remove_pipe("id_rule_ner")
        nlp.add_pipe("id_rule_ner", config={"conventions": conv})
        for text, expected in cases:
            total += 1
            got = [(e.text, e.label_) for e in nlp(text).ents]
            if got != expected:
                fails += 1
                print(f"FAIL [{conv}] {text}\n      expected {expected}\n      got      {got}  tokens={[t.text for t in nlp.make_doc(text)]}")
    print(f"{total - fails}/{total} cases pass")
    sys.exit(1 if fails else 0)


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else None)

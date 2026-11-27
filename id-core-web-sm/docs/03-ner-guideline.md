# 03 · NER annotation guideline (Indonesian, OntoNotes-18)

**Version 0.1 (draft).** This is the reference for every annotator, every rule and every LLM prompt in this project. It adapts the OntoNotes 5.0 / BBN entity guidelines to Indonesian. Version it: when an adjudication creates a new rule, add it to the [decision log](#decision-log) and bump the version.

## General rules

1. **Annotate names and specific expressions, not generic mentions.** `pemilu` (an election) → O; `Pemilu 2024` → EVENT. `presiden` → O; `Presiden Joko Widodo` → `Joko Widodo` PERSON.
2. **No nesting. Take the longest span with a single meaning.** `Universitas Indonesia` → ORG (not ORG containing GPE). `Bandara Soekarno-Hatta` → FAC.
3. **Boundaries:**
   - Include internal punctuation (`Soekarno-Hatta`, `S.A.`).
   - Exclude surrounding quotes, brackets and sentence punctuation.
   - Exclude clitics: in `Jakartanya`, annotate only `Jakarta` (character offsets allow this).
4. **Titles, honorifics and degrees are not part of PERSON:** `Pak`, `Bu`, `Bapak`, `Ibu`, `Presiden`, `Menteri`, `H.`/`Hj.` (haji), `Prof.`, `Dr.`, `Ir.`, `KH`, and degrees after the name (`S.H.`, `M.Hum.`). Example: `Prof. Dr. B.J. Habibie` → `B.J. Habibie`.
5. **Classifier-like heads are excluded for NORP and LANGUAGE:** `suku [Jawa]NORP`, `umat [Muslim]NORP`, `warga [Indonesia]NORP`, `bahasa [Inggris]LANGUAGE`. Acronyms that are the whole expression stay whole: `[WNI]NORP`.
6. **Generic heads that are part of an official name are included:** `[Jalan Sudirman]FAC`, `[Gunung Merapi]LOC`, `[Kabupaten Bogor]GPE`, `[Kementerian Keuangan]ORG`.
7. **Annotate what the text means in context.** `Jakarta menolak usulan itu` (the city government) → still GPE (OntoNotes tags GPEs as GPE even when they act as organisations). `Pemprov DKI Jakarta` → ORG.
8. **Annotate lowercased or informal mentions too:** `jokowi`, `jkt`, `indomie`.
9. **When unsure, annotate your best guess and add a comment.** Don't leave the span unlabelled. Unsure cases go to adjudication.

## Labels

### Names

| Label | Definition | Indonesian examples (annotated part in **bold**) | Not this label |
|---|---|---|---|
| **PERSON** | People, including fictional characters, and families | **Joko Widodo**, **Jokowi**, **Ibu Kartini** → **Kartini**, **keluarga Cendana** → **Cendana** | Titles (rule 4); groups of people → NORP |
| **NORP** | Nationalities, ethnic groups, religious and political groups (not parties) | suku **Batak**, orang **Tionghoa**, umat **Kristen**, kaum **Nahdliyin**, **WNI**, **Muslim** | Political parties → ORG (**PDI-P**, **Golkar**) |
| **FAC** | Built structures: buildings, airports, stations, ports, roads, bridges, stadiums, monuments | **Bandara Soekarno-Hatta**, **Jalan Sudirman**, **Tol Cipularang**, **Monas**, **Stadion Gelora Bung Karno**, **Istana Negara**, **Gedung DPR** | Organisations housed in them → ORG (**DPR**) |
| **ORG** | Companies, agencies, institutions, parties, sports teams, media, bands | **Kementerian Keuangan**, **DPR**, **KPK**, **Polda Metro Jaya**, **PT Telkom Indonesia**, **Gojek**, **Persib Bandung**, **Timnas Indonesia**, **Kompas**, **Universitas Gadjah Mada** | A product of a company → PRODUCT |
| **GPE** | Countries, provinces, regencies, cities, districts, villages: places with a government | **Indonesia**, **Jawa Barat**, **DKI Jakarta**, **Kabupaten Bogor**, **Kota Bandung**, **Desa Sukamaju**, **Bali** (also a province) | Pure geography → LOC |
| **LOC** | Places without a government: mountains, rivers, seas, straits, islands that aren't administrative units, regions, continents | **Gunung Merapi**, **Sungai Ciliwung**, **Selat Sunda**, **Laut Jawa**, **Pulau Jawa**, **Sumatra**, **Asia Tenggara**, **Timur Tengah** | Islands that are also provinces (Bali, Bangka Belitung) → GPE |
| **PRODUCT** | Vehicles, devices, software, branded foods and drinks, weapons | **Toyota Avanza**, **iPhone 15**, **Android**, **Indomie**, **KRI Nanggala** | Generic food (`rendang`, `nasi goreng`) → O; the company → ORG |
| **EVENT** | Named events: wars, sports events, named elections, disasters, festivals | **Piala Dunia 2022**, **Asian Games 2018**, **Pemilu 2024**, **Perang Dunia II**, **Reformasi 1998**, **Tsunami Aceh 2004**, **Liga 1** | Generic `konser`, `wisuda`, `pilkada` → O; holidays → DATE |
| **WORK_OF_ART** | Titles of books, songs, films, TV shows, paintings, games | **Laskar Pelangi**, **Indonesia Raya**, **Bumi Manusia**, **Si Doel Anak Sekolahan** | Newspapers/channels → ORG |
| **LAW** | Named laws, regulations and legal documents | **UU No. 11 Tahun 2008 tentang ITE**, **UU ITE**, **UUD 1945**, **KUHP**, **Perpres No. 54/2018**, **Perda DKI No. 1/2014** | Pancasila (ideology) → O |
| **LANGUAGE** | Named languages | bahasa **Indonesia**, bahasa **Jawa**, bahasa **Inggris** (rule 5) | The country/people → GPE/NORP |

### Numbers and time

| Label | Definition | Examples (annotated part in **bold**) | Notes |
|---|---|---|---|
| **DATE** | Absolute or relative dates and periods, including holidays | **17 Agustus 1945**, **Senin (24/8)**, **tahun 2014**, **2014-2019**, **bulan lalu**, **kemarin**, **pekan depan**, **Lebaran**, **Idul Fitri**, **Natal**, **Ramadan** | Include the day of week and the bracketed date together |
| **TIME** | Times shorter than a day | **pukul 10.00 WIB**, **pagi ini**, **malam tadi**, **dua jam** | |
| **PERCENT** | Percentages | **5 persen**, **5%**, **setengah persen** | |
| **MONEY** | Monetary amounts with their unit | **Rp 5 juta**, **Rp5 juta**, **US$ 10 miliar**, **500 ribu rupiah**, **188 juta franc** | |
| **QUANTITY** | Measurements with a unit (weight, distance, area, temperature, speed) | **5 km**, **3 ton**, **40 derajat Celsius**, **2.000 hektare** | |
| **ORDINAL** | Ordinal numbers | **pertama**, **kedua**, **ke-3**, **ketiga** | `pertama kali`: only **pertama** |
| **CARDINAL** | Other numbers, **without the counted noun** | **dua** orang, **12** kota, **ratusan** warga, salah **satu** | NER UGM's QUANTITY includes the noun ("12 kota"); re-cut to the number |

## Hard cases

| Case | Decision |
|---|---|
| `pemerintah Indonesia`, `Presiden RI` | `Indonesia`/`RI` → GPE; `pemerintah`/`Presiden` → O |
| `Pemprov DKI`, `Pemkot Surabaya` | Whole span → ORG |
| `Bank Indonesia` | ORG (whole name; don't nest GPE) |
| `Jawa` | Island → LOC; `Jawa Barat/Tengah/Timur` → GPE; `suku Jawa` → NORP `Jawa`; `bahasa Jawa` → LANGUAGE `Jawa` |
| `Papua`, `Bali`, `Aceh` | GPE (province) unless clearly the island as geography (`Pulau Bali`) → LOC |
| Media outlets (`detikcom`, `Kompas`, `Tempo`) | ORG; their websites as products (`kompas.com`) → ORG too |
| Apps and platforms (`Twitter`, `Instagram`, `Gojek`) | As a company → ORG; as software (`aplikasi Gojek`, `di Instagram`) → PRODUCT |
| `Piala Presiden` without a year | EVENT (named competition) |
| `Senin (24/8/2014)` | One DATE span from `Senin` to `)` inclusive |
| `Rp 40-50 juta per bulan` | MONEY `Rp 40-50 juta`; `per bulan` → O |
| `dua orang polisi` | CARDINAL `dua` only |

## Decision log

| Version | Date | Decision |
|---|---|---|
| 0.1 | 2026-11-26 | First draft from OntoNotes 5.0 categories and the label inventories of NERGRIT, NERP, NER UI, NER UGM, SINGGALANG and WikiANN. |

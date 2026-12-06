"""Fill the empty `label` column of the test split from the official SemEval-2014 Task 4 gold test file.

The source dataset (tomaarsen/setfit-absa-semeval-*) ships its test split without labels. The gold
XML (ABSA_Gold_TestData/{Restaurants,Laptops}_Test_Gold.xml, e.g. from alexcadillon/SemEval2014Task4)
has every aspect term with its character offset and polarity. Each row is matched on the English
sentence, the English span and its occurrence (ordinal_en); every row must match exactly once.

Usage: python add_test_labels.py DATA_DIR GOLD_XML
"""

import os
import sys
import xml.etree.ElementTree as ET

import pandas as pd

data_dir, gold_xml = sys.argv[1], sys.argv[2]
gold = {}
for s in ET.parse(gold_xml).getroot().iter("sentence"):
    text = s.find("text").text
    for a in s.iter("aspectTerm"):
        term, start = a.get("term"), int(a.get("from"))
        k, p = 0, text.find(term)
        while 0 <= p < start:  # ordinal counted like SetFit (overlapping)
            k += 1
            p = text.find(term, p + 1)
        for t in {text, text.strip()}:
            gold.setdefault((t, term, k), set()).add(a.get("polarity"))

path = os.path.join(data_dir, "test-00000-of-00001.parquet")
df = pd.read_parquet(path)
labels = []
for t, s, o in zip(df.text_en, df.span_en, df.ordinal_en):
    m = gold.get((t, s, int(o))) or gold.get((t.strip(), s, int(o)))
    assert m and len(m) == 1, (t, s, o, m)
    labels.append(next(iter(m)))
df["label"] = labels
df.to_parquet(path, index=False)
print(path, df.label.value_counts().to_dict())

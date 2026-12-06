"""Show predictions of a full model on test sentences (with gold) and a few new sentences.

Usage: python demo_predict.py {restaurants,laptops}
"""

import random
import sys
from collections import defaultdict

from datasets import load_dataset
from setfit import AbsaModel

domain = sys.argv[1] if len(sys.argv) > 1 else "restaurants"
repo = f"firqaaa/setfit-absa-indo-sentence-bert-base-{domain}"
model = AbsaModel.from_pretrained(f"{repo}-aspect", f"{repo}-polarity", spacy_model="id_core_web_lg")

test = load_dataset(f"firqaaa/setfit-absa-semeval-{domain}-id", split="test")
gold = defaultdict(list)
en = {}
for r in test:
    gold[r["text"]].append((r["span"], r["label"]))
    en[r["text"]] = r["text_en"]
texts = sorted(gold)
random.Random(7).shuffle(texts)
texts = texts[:12]

print("=== test sentences (gold labels from SemEval-2014) ===")
for t, preds in zip(texts, model.predict(texts)):
    print(f"\nID:   {t}\nEN:   {en[t].strip()}")
    print("gold:", "; ".join(f"{s} → {l}" for s, l in gold[t]))
    print("pred:", "; ".join(f"{p['span']} → {p['polarity']}" for p in preds) or "(none)")

NEW = {"restaurants": [
    "Makanannya enak, tetapi tempatnya terlalu ramai.",
    "Pelayannya ramah dan sigap, tapi harga minumannya mahal sekali.",
    "Nasi gorengnya hambar, sedangkan sate ayamnya juara.",
    "Kami menunggu hampir satu jam sampai pesanan datang.",
    "Suasananya nyaman untuk makan malam bersama keluarga.",
], "laptops": [
    "Baterainya awet, tetapi layarnya terlalu redup.",
    "Keyboard laptop ini empuk dan nyaman dipakai mengetik seharian.",
    "Kipasnya berisik sekali saat bermain game, padahal performanya biasa saja.",
    "Harganya mahal, tapi kualitas layar dan speakernya sepadan.",
    "Layanan purnajual mereka lambat menanggapi keluhan saya.",
]}
new = NEW[domain]
print("\n=== new sentences ===")
for t, preds in zip(new, model.predict(new)):
    print(f"\n{t}\npred:", "; ".join(f"{p['span']} → {p['polarity']}" for p in preds) or "(none)")

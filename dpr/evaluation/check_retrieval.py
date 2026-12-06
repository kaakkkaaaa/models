"""Quick retrieval check: 5 Indonesian questions against 4 short passages, with the encoders loaded from the Hub.

With working weights every question picks its own passage (both Borobudur questions -> Candi Borobudur). With
random encoder weights (the old pytorch_model.bin problem, see ../hub/make_safetensors.py) the picks look
arbitrary, often the same passage for every question.

Usage: python check_retrieval.py [single|multiset]
"""
import sys

import torch
import transformers
from transformers import DPRContextEncoder, DPRContextEncoderTokenizer, DPRQuestionEncoder, DPRQuestionEncoderTokenizer

NAMES = {"single": "single-squad-base", "multiset": "multiset-base"}
pair = sys.argv[1] if len(sys.argv) > 1 else "single"
print("transformers", transformers.__version__, "torch", torch.__version__, "pair", pair)
Q = f"firqaaa/indo-dpr-question_encoder-{NAMES[pair]}"
C = f"firqaaa/indo-dpr-ctx_encoder-{NAMES[pair]}"
q_tok, q_enc = DPRQuestionEncoderTokenizer.from_pretrained(Q), DPRQuestionEncoder.from_pretrained(Q).eval()
c_tok, c_enc = DPRContextEncoderTokenizer.from_pretrained(C), DPRContextEncoder.from_pretrained(C).eval()
passages = [
    ("Candi Borobudur", "Candi Borobudur adalah candi Buddha terbesar di dunia yang terletak di Magelang, Jawa Tengah. Candi ini dibangun pada abad ke-9 pada masa Dinasti Syailendra."),
    ("Danau Toba", "Danau Toba adalah danau vulkanik terbesar di Indonesia yang terletak di Sumatera Utara. Di tengah danau terdapat Pulau Samosir."),
    ("Komodo", "Komodo adalah spesies kadal terbesar di dunia yang hidup di Pulau Komodo, Rinca, dan Flores di Nusa Tenggara Timur."),
    ("Rendang", "Rendang adalah masakan daging berbumbu yang dimasak lama dengan santan, berasal dari Minangkabau, Sumatera Barat."),
]
questions = ["Di mana letak Candi Borobudur?", "Pulau apa yang berada di tengah Danau Toba?",
             "Apa kadal terbesar di dunia?", "Dari daerah mana rendang berasal?", "Kapan Candi Borobudur dibangun?"]
with torch.no_grad():
    p = c_tok([t for t, _ in passages], [x for _, x in passages], padding=True, truncation=True, max_length=256, return_tensors="pt")
    p_emb = c_enc(**p).pooler_output
    q = q_tok(questions, padding=True, truncation=True, max_length=64, return_tensors="pt")
    q_emb = q_enc(**q).pooler_output
print("embedding dim", p_emb.shape[-1])
scores = q_emb @ p_emb.T
for qs, s in zip(questions, scores):
    best = int(s.argmax())
    print(f"{qs!r} -> {passages[best][0]}  scores={[round(float(x),1) for x in s]}")

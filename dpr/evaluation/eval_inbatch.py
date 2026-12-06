"""In-batch evaluation of a DPR question/context encoder pair, the way Haystack 1.x scores its dev set.

The dev file is read in order and cut into batches of 16 questions. Each question brings its first positive
passage and its first hard negative, so a full batch has 32 candidate passages. Every question is scored
against every candidate in its batch, and the candidate with the highest dot product is its prediction.

Reported metrics (they match the names in the model cards):
- positive F1: the share of questions whose own positive is ranked first (top-1 accuracy over the batch)
- accuracy, macro F1, weighted F1: over all (question, candidate) pairs, with label 1 for the question's own
  positive and prediction 1 for its top-ranked candidate
- average rank: mean 0-based rank of the question's own positive
- accuracy and F1: (accuracy + positive F1) / 2

A question without a hard negative gets an empty passage instead, as in Haystack, so every question brings two
passages and the pair counts match the supports in the model cards. One difference: Haystack picks a random hard
negative per question, while this script takes the first, so the numbers can differ slightly from Haystack's.

The dev file must be in the DPR / Haystack format (a JSON list of {question, positive_ctxs, hard_negative_ctxs}),
for example dev.json from firqaaa/indo-biencoder-nq-dev.

Usage:
    python eval_inbatch.py DEV_JSON [--pair multiset|single] [--batch 16] [--limit N]
"""
import argparse
import json

import torch
from transformers import DPRContextEncoder, DPRContextEncoderTokenizer, DPRQuestionEncoder, DPRQuestionEncoderTokenizer

PAIRS = {
    "single": ("firqaaa/indo-dpr-question_encoder-single-squad-base", "firqaaa/indo-dpr-ctx_encoder-single-squad-base"),
    "multiset": ("firqaaa/indo-dpr-question_encoder-multiset-base", "firqaaa/indo-dpr-ctx_encoder-multiset-base"),
}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("dev_json")
    ap.add_argument("--pair", choices=PAIRS, default="multiset")
    ap.add_argument("--batch", type=int, default=16)
    ap.add_argument("--limit", type=int, default=None, help="only the first N questions")
    ap.add_argument("--max-query", type=int, default=64)
    ap.add_argument("--max-passage", type=int, default=256)
    a = ap.parse_args()

    dev = json.load(open(a.dev_json))[: a.limit]
    device = "cuda" if torch.cuda.is_available() else "mps" if torch.backends.mps.is_available() else "cpu"
    q_name, c_name = PAIRS[a.pair]
    q_tok, c_tok = DPRQuestionEncoderTokenizer.from_pretrained(q_name), DPRContextEncoderTokenizer.from_pretrained(c_name)
    q_enc = DPRQuestionEncoder.from_pretrained(q_name).to(device).eval()
    c_enc = DPRContextEncoder.from_pretrained(c_name).to(device).eval()

    n = hits = pairs = 0
    rank_sum = 0
    for start in range(0, len(dev), a.batch):
        rows = dev[start: start + a.batch]
        cands = []
        for r in rows:  # own positive at 2*i, hard negative at 2*i + 1
            cands.append(r["positive_ctxs"][0])
            cands.append(r["hard_negative_ctxs"][0] if r["hard_negative_ctxs"] else {"title": "", "text": ""})
        with torch.no_grad():
            q = q_tok([r["question"] for r in rows], padding=True, truncation=True, max_length=a.max_query,
                      return_tensors="pt").to(device)
            p = c_tok([c["title"] for c in cands], [c["text"] for c in cands], padding=True, truncation="only_second",
                      max_length=a.max_passage, return_tensors="pt").to(device)
            scores = q_enc(**q).pooler_output @ c_enc(**p).pooler_output.T  # (B, 2B)
        gold = torch.arange(len(rows), device=device) * 2
        gold_score = scores.gather(1, gold[:, None])
        rank_sum += int((scores > gold_score).sum())
        hits += int((scores.argmax(1) == gold).sum())
        n += len(rows)
        pairs += scores.numel()
        if (start // a.batch) % 50 == 0:
            print(f"{n}/{len(dev)} questions, running positive F1 {hits / n:.4f}", flush=True)

    # One true and one predicted positive per question, so the confusion counts follow from hits.
    tp, fp, fn = hits, n - hits, n - hits
    tn = pairs - tp - fp - fn
    f1_pos = 2 * tp / (2 * tp + fp + fn)
    f1_neg = 2 * tn / (2 * tn + fp + fn)
    acc = (tp + tn) / pairs
    res = {
        "pair": a.pair, "dev_file": a.dev_json, "questions": n, "positive_pairs": n, "negative_pairs": pairs - n,
        "positive_f1": round(f1_pos, 4), "accuracy": round(acc, 4), "f1_macro": round((f1_pos + f1_neg) / 2, 4),
        "f1_weighted": round((f1_pos * n + f1_neg * (pairs - n)) / pairs, 4),
        "acc_and_f1": round((acc + f1_pos) / 2, 4), "average_rank": round(rank_sum / n, 4),
    }
    print(json.dumps(res, indent=2))


if __name__ == "__main__":
    main()

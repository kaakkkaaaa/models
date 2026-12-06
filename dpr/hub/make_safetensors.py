"""Write model.safetensors with DPR weight names for a Haystack-saved DPR encoder.

Haystack 1.x saves each encoder with plain BERT weight names (encoder.layer.0...). transformers'
DPRQuestionEncoder / DPRContextEncoder expect <question_encoder|ctx_encoder>.bert_model.<key>, so loading the
Haystack file gives random encoder weights, with only a warning. This script renames the keys and drops the
BERT pooler (DPR uses the [CLS] hidden state, not the pooler).

SRC is either
- a Hub repo id whose pytorch_model.bin has the plain BERT keys (how the firqaaa/indo-dpr-* repos were
  published; their model.safetensors files were made with this script on 2026-12-06), or
- a local Haystack output folder (query_encoder/ or passage_encoder/ from training/train_dpr.py) with
  language_model.bin and language_model_config.json. A DPR config.json is written next to the weights.

The output goes to OUT_DIR only. Nothing is uploaded.

Usage: python make_safetensors.py SRC {question_encoder,ctx_encoder} OUT_DIR
"""
import json
import os
import shutil
import sys

import torch
from safetensors.torch import save_file

TOKENIZER_FILES = ["vocab.txt", "tokenizer.json", "tokenizer_config.json", "special_tokens_map.json"]


def main():
    src, prefix, out = sys.argv[1:4]
    assert prefix in ("question_encoder", "ctx_encoder"), prefix
    os.makedirs(out, exist_ok=True)

    if os.path.isdir(src):  # local Haystack output
        weights = os.path.join(src, "language_model.bin")
        cfg = json.load(open(os.path.join(src, "language_model_config.json")))
        for k in ("_name_or_path", "_attn_implementation_autoset"):
            cfg.pop(k, None)
        cls = "DPRQuestionEncoder" if prefix == "question_encoder" else "DPRContextEncoder"
        cfg.update(model_type="dpr", architectures=[cls], name=cls, projection_dim=0)
        with open(os.path.join(out, "config.json"), "w") as f:
            json.dump(cfg, f, indent=2)
        for name in TOKENIZER_FILES:
            if os.path.exists(os.path.join(src, name)):
                shutil.copy(os.path.join(src, name), out)
    else:  # Hub repo
        from huggingface_hub import snapshot_download

        repo_dir = snapshot_download(src, allow_patterns=["*.json", "*.txt", "pytorch_model.bin"])
        weights = os.path.join(repo_dir, "pytorch_model.bin")
        for name in os.listdir(repo_dir):  # config and tokenizer, so OUT_DIR loads on its own
            if name.endswith((".json", ".txt")):
                shutil.copy(os.path.join(repo_dir, name), out)

    sd = torch.load(weights, map_location="cpu", weights_only=True)
    new = {f"{prefix}.bert_model.{k}": v.contiguous() for k, v in sd.items()
           if not k.startswith("pooler.") and k != "embeddings.position_ids"}
    save_file(new, os.path.join(out, "model.safetensors"), metadata={"format": "pt"})
    print(src, len(new), "tensors ->", os.path.join(out, "model.safetensors"))


if __name__ == "__main__":
    main()

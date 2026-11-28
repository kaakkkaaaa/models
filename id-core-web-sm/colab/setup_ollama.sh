#!/usr/bin/env bash
# Runs ON the Colab VM (uploaded and started by `pixi run colab-up`).
# Installs Ollama, starts `ollama serve` in the background on 127.0.0.1:11434
# (reachable from the Mac only through `pixi run colab-tunnel`), and pulls the model.
# Safe to re-run: each step is skipped when already done.
set -euo pipefail
MODEL="${1:-qwen3:8b}"
PARALLEL="${2:-4}"

if ! command -v ollama >/dev/null; then
  echo "== installing Ollama"
  # Recent installers unpack .tar.zst; pciutils/lshw let the installer find the GPU.
  apt-get -qq update >/dev/null
  apt-get -qq install -y zstd pciutils lshw >/dev/null
  curl -fsSL https://ollama.com/install.sh | sh
fi

if ! curl -sf http://127.0.0.1:11434/api/version >/dev/null; then
  echo "== starting ollama serve (OLLAMA_NUM_PARALLEL=$PARALLEL)"
  # setsid + nohup: the server must outlive this SSH command.
  OLLAMA_HOST=127.0.0.1:11434 OLLAMA_NUM_PARALLEL="$PARALLEL" OLLAMA_KEEP_ALIVE=-1 \
    setsid nohup ollama serve >/content/ollama.log 2>&1 < /dev/null &
  for _ in $(seq 60); do curl -sf http://127.0.0.1:11434/api/version >/dev/null && break; sleep 1; done
fi
curl -sf http://127.0.0.1:11434/api/version && echo

echo "== pulling $MODEL"
ollama pull "$MODEL" 2>&1 | tail -n 3
ollama list
# Load the model once so `ollama ps` can confirm it sits on the GPU.
ollama run "$MODEL" --think=false "Jawab satu kata: halo" >/dev/null 2>&1 || true
ollama ps
nvidia-smi --query-gpu=name,memory.used,memory.total --format=csv

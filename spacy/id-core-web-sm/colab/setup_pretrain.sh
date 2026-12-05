#!/usr/bin/env bash
# Runs ON the Colab VM (uploaded by `pixi run pretrain-upload`, started by `pixi run pretrain-start`).
# Installs the same spaCy/Thinc as uv.lock, unpacks the raw text and starts
# `spacy pretrain` on the GPU in the background. Output: /content/pretrain/out
# (model{epoch}.bin, model-last.bin), log: /content/pretrain/pretrain.log.
# Usage: setup_pretrain.sh [EPOCHS] [TEXT_BASENAME] [OUT_DIR] [RESUME_BIN]
#   defaults: 3 wikipedia-id out (expects TEXT_BASENAME.jsonl.gz in /content/pretrain).
#   RESUME_BIN: continue from saved weights; from modelN.bin spaCy starts at pass N+1.
# Two runs can share one T4: each uses one CPU core, and the GPU is mostly idle.
set -euo pipefail
cd /content/pretrain
EPOCHS="${1:-3}"
TEXT="${2:-wikipedia-id}"
OUT="${3:-out}"
RESUME="${4:-}"
CFG="${PRETRAIN_CFG:-pretrain.cfg}"   # e.g. PRETRAIN_CFG=pretrain-vectors.cfg VECTORS=vectors
VECTORS="${VECTORS:-}"

if ! python -c "import spacy, sys; sys.exit(spacy.__version__ != '3.8.18')" 2>/dev/null; then
  echo "== installing spaCy 3.8.18 / Thinc 8.3.14"
  pip install -q "spacy==3.8.18" "thinc==8.3.14"
fi
python -c "import cupy; print('cupy', cupy.__version__, 'GPU', cupy.cuda.runtime.getDeviceProperties(0)['name'].decode())"

[ -f "$TEXT.jsonl" ] || { echo "== unpacking $TEXT"; gunzip -k "$TEXT.jsonl.gz"; }
wc -l "$TEXT.jsonl"

if pgrep -f "[s]pacy pretrain $CFG $OUT " >/dev/null; then
  echo "pretraining into $OUT already running"; exit 0
fi
LOG=pretrain.log
[ "$OUT" = out ] || LOG="pretrain-$OUT.log"
echo "== starting spacy pretrain ($CFG) on $TEXT ($EPOCHS epochs) -> $OUT, log $LOG"
mkdir -p "$OUT"
PYTHONUNBUFFERED=1 setsid nohup python -m spacy pretrain "$CFG" "$OUT" --code id_tokenizer.py --gpu-id 0 \
  --paths.raw_text "$TEXT.jsonl" --paths.tokenizer_lexicon lexicon.json ${VECTORS:+--paths.vectors "$VECTORS"} \
  --pretraining.max_epochs "$EPOCHS" ${RESUME:+--resume-path "$RESUME"} > "$LOG" 2>&1 < /dev/null &
sleep 60
tail -n 5 "$LOG"

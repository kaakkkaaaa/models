#!/usr/bin/env bash
# Runs ON the Colab VM. Installs the same spaCy/Thinc as uv.lock plus spacy-transformers, unpacks the
# training data and starts `spacy train` on the GPU in the background.
# Expects in /content/trf: trf.cfg, data.tar (train/ and dev/ .spacy files).
# Output: /content/trf/OUT (model-best, model-last), log: /content/trf/train-OUT.log.
# Usage: setup_trf.sh [SEED] [OUT]   defaults: 0 trf-s0
set -euo pipefail
cd /content/trf
SEED="${1:-0}"
OUT="${2:-trf-s$SEED}"

if ! python -c "import spacy, spacy_transformers, sys; sys.exit(spacy.__version__ != '3.8.18')" 2>/dev/null; then
  echo "== installing spaCy 3.8.18 / Thinc 8.3.14 / spacy-transformers 2.0.3"
  pip install -q "spacy==3.8.18" "thinc==8.3.14" "spacy-transformers==2.0.3"
fi
python -c "import cupy, torch; print('cupy', cupy.__version__, '| torch', torch.__version__, 'CUDA', torch.version.cuda, '|', torch.cuda.get_device_name(0))"

[ -d data ] || { mkdir data && tar -xf data.tar -C data; }
ls data/train data/dev

if pgrep -f "[s]pacy train trf.cfg --output $OUT " >/dev/null; then
  echo "training into $OUT already running"; exit 0
fi
LOG="train-$OUT.log"
echo "== starting spacy train (seed $SEED) -> $OUT, log $LOG"
PYTHONUNBUFFERED=1 setsid nohup python -m spacy train trf.cfg --output "$OUT" --gpu-id 0 \
  --paths.train data/train --paths.dev data/dev --system.seed "$SEED" > "$LOG" 2>&1 < /dev/null &
sleep 120
tail -n 8 "$LOG"

#!/usr/bin/env bash
# Runs ON the Colab VM (uploaded by `colab_500.sh upload`, started by `colab_500.sh start`).
# Installs the same setfit / sentence-transformers / transformers as the few-shot runs on the Mac, records the
# versions and the GPU, and starts the 500-per-class runs (run_all.sh STAGE=500) in the background.
# Colab's own torch build (with CUDA) is kept.
#
# Output: /content/setfit/runs.nosync (result.json per run, models with SAVE=1), log: /content/setfit/run_500.log
# Environment variables passed through to run_all.sh: SAVE, EXTRA, BODIES, TASKS.
set -euo pipefail
cd /content/setfit

if ! python -c "import setfit, sys; sys.exit(setfit.__version__ != '1.2.0')" 2>/dev/null; then
  echo "== installing setfit 1.2.0"
  pip install -q "setfit==1.2.0" "sentence-transformers==6.3.0" "transformers==5.26.0" "datasets==5.2.0"
fi
python - <<'EOF' | tee versions.txt
import platform, torch, setfit, sentence_transformers, transformers, datasets, sklearn
print("python", platform.python_version())
print("torch", torch.__version__, "cuda", torch.version.cuda)
print("gpu", torch.cuda.get_device_name(0) if torch.cuda.is_available() else "none")
for m in (setfit, sentence_transformers, transformers, datasets, sklearn):
    print(m.__name__, m.__version__)
EOF
python -c "import torch, sys; sys.exit(0 if torch.cuda.is_available() else 'no GPU on this machine')"

if pgrep -f "[r]un_all.sh" >/dev/null; then
  echo "run_all.sh already running"; exit 0
fi
echo "== starting the 500-per-class runs (SAVE=${SAVE:-0} EXTRA='${EXTRA:-}'), log run_500.log"
OUT=runs.nosync STAGE=500 SAVE="${SAVE:-0}" EXTRA="${EXTRA:-}" \
  BODIES="${BODIES:-sbert indobert}" TASKS="${TASKS:-smsa emot indolem}" TOKENIZERS_PARALLELISM=false \
  PYTHONUNBUFFERED=1 setsid nohup bash run_all.sh > run_500.log 2>&1 < /dev/null &
sleep 90
grep -E "^===|train [0-9]+ of|Num unique pairs|Traceback|Error" run_500.log | tail -n 5

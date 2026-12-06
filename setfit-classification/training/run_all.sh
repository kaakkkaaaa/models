#!/usr/bin/env bash
# Run every configuration of the experiment, then summarize.
#
#   bodies    sbert    = firqaaa/indo-sentence-bert-base
#             indobert = indobenchmark/indobert-base-p1 (baseline: no Sentence-BERT training)
#   few-shot  8 and 64 examples per class, seeds 0-9 (the SetFit paper's splits), every task
#   500-shot  one run per task (seed 42); IndoLEM once per fold (0-4), as its paper averages over folds
#
# A run that already has result.json is skipped, so the script can be restarted after an interruption.
#
# Environment variables:
#   OUT=runs.nosync    output folder, relative to the current directory (.nosync: iCloud skips it)
#   STAGE=all          all | fewshot | 500
#   BODIES="sbert indobert"
#   TASKS="smsa emot indolem"
#   SEEDS="0 1 2 3 4 5 6 7 8 9"
#   SAVE=0             1 = also save the 500-shot models (about 500 MB each)
#   EXTRA=""           extra flags for every run, e.g. "--amp"
set -euo pipefail

OUT=${OUT:-runs.nosync}
mkdir -p "$OUT"
OUT=$(cd "$OUT" && pwd)  # relative to where the script is called from
cd "$(dirname "$0")"
STAGE=${STAGE:-all}
BODIES=${BODIES:-"sbert indobert"}
TASKS=${TASKS:-"smsa emot indolem"}
SEEDS=${SEEDS:-"0 1 2 3 4 5 6 7 8 9"}
SAVE=${SAVE:-0}
EXTRA=${EXTRA:-}

base_of() {
  case "$1" in
    sbert) echo "firqaaa/indo-sentence-bert-base" ;;
    indobert) echo "indobenchmark/indobert-base-p1" ;;
    *) echo "unknown body: $1" >&2; exit 1 ;;
  esac
}

run() {  # run BODY TASK SHOTS SEED DIR [flags...]
  local body=$1 task=$2 shots=$3 seed=$4 dir=$5; shift 5
  if [[ -f "$dir/result.json" ]]; then echo "skip $dir"; return; fi
  echo "=== $dir"
  # shellcheck disable=SC2086
  python train_setfit.py --task "$task" --shots "$shots" --seed "$seed" --base "$(base_of "$body")" \
    --out "$dir" "$@" $EXTRA
  rm -rf "$dir/checkpoints"
}

if [[ $STAGE == all || $STAGE == fewshot ]]; then
  for body in $BODIES; do for task in $TASKS; do for shots in 8 64; do for seed in $SEEDS; do
    run "$body" "$task" "$shots" "$seed" "$OUT/$body/$task/$shots-shot/seed$seed"
  done; done; done; done
fi

if [[ $STAGE == all || $STAGE == 500 ]]; then
  save=(); [[ $SAVE == 1 ]] && save=(--save)
  for body in $BODIES; do for task in $TASKS; do
    if [[ $task == indolem ]]; then
      for fold in 0 1 2 3 4; do
        run "$body" "$task" 500 42 "$OUT/$body/$task/500-shot/fold$fold" --fold "$fold" ${save[@]+"${save[@]}"}
      done
    else
      run "$body" "$task" 500 42 "$OUT/$body/$task/500-shot/seed42" ${save[@]+"${save[@]}"}
    fi
  done; done
fi

python summarize.py "$OUT" | tee "$OUT/results.md"

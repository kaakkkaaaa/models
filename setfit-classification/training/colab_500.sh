#!/usr/bin/env bash
# Runs on the Mac. Drives the 500-per-class runs on a Colab GPU with the Colab CLI (`pip install google-colab-cli`).
#
#   colab_500.sh up [GPU]     start a GPU machine (default T4) as session "setfit"
#   colab_500.sh upload       copy the training scripts and setup_500.sh to /content/setfit
#   colab_500.sh start        install packages and start the runs in the background
#                             (SAVE=1 keeps the models; EXTRA="--amp" for mixed precision)
#   colab_500.sh log          progress: finished runs, the last log lines, GPU use
#   colab_500.sh watch        every 5 minutes, copy results to runs.nosync next to this script; stops when the runs are done
#                             or the session is gone. Run it under `caffeinate -is` (see the README)
#   colab_500.sh models       copy the saved models (SAVE=1), one tar stream per run
#   colab_500.sh down         stop the session, so compute units stop being billed
#
# A run that already has result.json is skipped, so after a lost session: up, upload, push results back with
# `colab_500.sh restore`, start.
set -uo pipefail
HERE=$(cd "$(dirname "$0")" && pwd)
LOCAL="$HERE/runs.nosync"
S=setfit
R=/content/setfit
COLAB="${COLAB:-colab}"

ssh_() { "$COLAB" ssh -s "$S" -- "$@" < /dev/null; }

# Copy result.json files (and the log and versions) from the VM into LOCAL. Models stay on the VM.
fetch_results() {
  mkdir -p "$LOCAL"
  "$COLAB" ssh -s "$S" -- "cd $R && tar czf - --exclude=model --exclude=checkpoints runs.nosync run_500.log versions.txt 2>/dev/null" \
    < /dev/null > "$LOCAL/.colab.tgz.part" 2>/dev/null || return 1
  [ -s "$LOCAL/.colab.tgz.part" ] || return 1
  tar xzf "$LOCAL/.colab.tgz.part" -C "$LOCAL" --strip-components=1 runs.nosync 2>/dev/null
  mkdir -p "$LOCAL/colab"
  tar xzf "$LOCAL/.colab.tgz.part" -C "$LOCAL/colab" run_500.log versions.txt 2>/dev/null
  rm -f "$LOCAL/.colab.tgz.part"
}

case "${1:-}" in
  up)
    "$COLAB" new --gpu "${2:-T4}" -s "$S" ;;
  upload)
    ssh_ mkdir -p "$R" &&
    for f in data.py train_setfit.py run_all.sh summarize.py setup_500.sh; do
      "$COLAB" upload -s "$S" "$HERE/$f" "$R/$f" || exit 1
    done && echo "uploaded to $R" ;;
  restore)
    # Push the 500-shot results already on the Mac back to a new session, so run_all.sh skips them.
    (cd "$LOCAL/.." && find runs.nosync -path '*500-shot*' -name result.json | tar czf - -T -) |
      "$COLAB" ssh -s "$S" -- "mkdir -p $R && tar xzf - -C $R" && echo "restored" ;;
  start)
    ssh_ "SAVE=${SAVE:-0} EXTRA='${EXTRA:-}' bash $R/setup_500.sh" ;;
  log)
    ssh_ "cd $R && echo \"finished runs: \$(find runs.nosync -name result.json 2>/dev/null | wc -l) / 14\" &&
      grep -E '^===|Traceback|Error' run_500.log | tail -n 3; tail -c 400 run_500.log | tr '\r' '\n' | tail -n 2; echo;
      nvidia-smi --query-gpu=name,utilization.gpu,memory.used --format=csv,noheader" ;;
  watch)
    while true; do
      ok=0
      for try in 1 2 3; do  # a second ssh to the same session can be refused with HTTP 429
        state=$("$COLAB" ssh -s "$S" -- "pgrep -f '[r]un_all.sh' >/dev/null && echo RUNNING || echo IDLE" < /dev/null 2>/dev/null) && { ok=1; break; }
        sleep 30
      done
      [ $ok = 1 ] || { echo "$(date +%H:%M) session $S unreachable; stopping"; exit 1; }
      fetch_results || echo "$(date +%H:%M) fetch failed; retrying in 5 minutes"
      n=$(find "$LOCAL" -path '*500-shot*' -name result.json | wc -l | tr -d ' ')
      echo "$(date +%H:%M) $state, $n / 14 runs on the Mac | $(tail -c 300 "$LOCAL/colab/run_500.log" 2>/dev/null | tr '\r' '\n' | grep -v '^\s*$' | tail -n 1 | cut -c1-110)"
      if echo "$state" | grep -q IDLE; then
        echo "runs finished (or stopped): check $LOCAL/colab/run_500.log"; exit 0
      fi
      sleep 300
    done ;;
  models)
    # One run at a time over ssh: `colab download` is unreliable for files this large.
    for d in $(ssh_ "cd $R && find runs.nosync -type d -name model"); do
      mkdir -p "$LOCAL/../$d"
      echo "== $d"
      "$COLAB" ssh -s "$S" -- "tar cf - -C $R/$d ." < /dev/null | tar xf - -C "$LOCAL/../$d" || exit 1
    done ;;
  down)
    "$COLAB" stop -s "$S" ;;
  *)
    sed -n '2,17p' "$0"; exit 1 ;;
esac

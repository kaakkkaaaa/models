#!/usr/bin/env bash
# Runs on the Mac. Every 5 minutes, copies the pretraining checkpoints from the
# Colab session to a local folder, so a reclaimed session loses at most ~5 minutes.
# Usage: colab/fetch_checkpoints.sh SESSION REMOTE_OUT_DIR LOCAL_DIR
# Stops when the session is gone, or when pretraining has finished (model-last.bin
# exists and no `spacy pretrain` runs into REMOTE_OUT_DIR).
set -uo pipefail
S="$1"; REMOTE="$2"; LOCAL="$3"
COLAB="${COLAB:-colab}"
mkdir -p "$LOCAL"
while true; do
  # retry: a second `colab ssh` to the same session (e.g. a manual check) is refused with HTTP 429
  for try in 1 2 3; do
    files=$("$COLAB" ssh -s "$S" -- "ls $REMOTE 2>/dev/null | grep '\.bin$'; pgrep -f '[s]pacy pretrain [^ ]*cfg $(basename "$REMOTE") ' >/dev/null && echo RUNNING; true" < /dev/null 2>/dev/null) && break
    [ "$try" = 3 ] && { echo "$(date +%H:%M) session $S unreachable; stopping"; ls -la "$LOCAL"; exit 1; }
    sleep 30
  done
  for f in $(echo "$files" | grep '\.bin$'); do
    "$COLAB" download -s "$S" "$REMOTE/$f" "$LOCAL/$f.part" < /dev/null >/dev/null 2>&1 && mv "$LOCAL/$f.part" "$LOCAL/$f"
  done
  "$COLAB" download -s "$S" "$(dirname "$REMOTE")/pretrain-$(basename "$REMOTE").log" "$LOCAL/pretrain.log" < /dev/null >/dev/null 2>&1 \
    || "$COLAB" download -s "$S" "$(dirname "$REMOTE")/pretrain.log" "$LOCAL/pretrain.log" < /dev/null >/dev/null 2>&1
  echo "$(date +%H:%M) $(echo $files | tr '\n' ' ') | $(tail -n 1 "$LOCAL/pretrain.log" 2>/dev/null)"
  if ! echo "$files" | grep -q RUNNING && echo "$files" | grep -q model-last.bin; then echo "finished"; ls -la "$LOCAL"; exit 0; fi
  sleep 300
done

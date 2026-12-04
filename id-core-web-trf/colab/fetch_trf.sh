#!/usr/bin/env bash
# Runs on the Mac (under caffeinate). Every 5 minutes, copies the training log from the Colab session;
# whenever model-best has changed and at least 30 minutes passed since the last copy, copies it too
# (as a tar, ~470 MB), so a reclaimed session loses little. Stops when training has finished
# (no `spacy train` process and model-last exists): then copies model-best and model-last.
# Usage: colab/fetch_trf.sh SESSION OUT LOCAL_DIR
set -uo pipefail
S="$1"; OUT="$2"; LOCAL="$3"
COLAB="${COLAB:-colab}"
RX="$(dirname "$0")/rx.sh"  # `colab ssh` is refused (HTTP 403), so remote commands go through `colab exec`
R=/content/trf
mkdir -p "$LOCAL"
last_copy=0; last_meta=""
fetch_model() {  # $1 = model-best or model-last
  "$RX" "$S" "cd $R/$OUT && tar -cf /content/$1.tar $1" 600 2>/dev/null | grep -q "^\[exit 0\]" &&
  "$COLAB" download -s "$S" "/content/$1.tar" "$LOCAL/$1.tar.part" < /dev/null >/dev/null 2>&1 &&
  mv "$LOCAL/$1.tar.part" "$LOCAL/$1.tar" && rm -rf "$LOCAL/$1" && tar -xf "$LOCAL/$1.tar" -C "$LOCAL" && rm "$LOCAL/$1.tar"
}
while true; do
  for try in 1 2 3; do
    state=$("$RX" "$S" "echo META:\$(md5sum $R/$OUT/model-best/meta.json 2>/dev/null | cut -c1-8); ls $R/$OUT; pgrep -f '[s]pacy train trf.cfg --output $OUT ' >/dev/null && echo RUNNING; true" 120 2>/dev/null) && echo "$state" | grep -q "^\[exit 0\]" && break
    [ "$try" = 3 ] && { echo "$(date +%H:%M) session $S unreachable; stopping"; ls -la "$LOCAL"; exit 1; }
    sleep 30
  done
  "$COLAB" download -s "$S" "$R/train-$OUT.log" "$LOCAL/train.log" < /dev/null >/dev/null 2>&1
  meta=$(echo "$state" | sed -n "s/^META://p")
  now=$(date +%s)
  if [ -n "$meta" ] && [ "$meta" != "$last_meta" ] && [ $((now - last_copy)) -ge 1800 ]; then
    fetch_model model-best && { last_meta="$meta"; last_copy=$now; echo "$(date +%H:%M) copied model-best"; }
  fi
  echo "$(date +%H:%M) $(grep -E '^ +[0-9]+ +[0-9]+ ' "$LOCAL/train.log" 2>/dev/null | tail -n 1 | awk '{print "step", $2, "score", $NF}')"
  if ! echo "$state" | grep -q RUNNING && echo "$state" | grep -q model-last; then
    fetch_model model-best && fetch_model model-last && echo "finished; copied model-best and model-last"
    ls -la "$LOCAL"; exit 0
  fi
  sleep 300
done

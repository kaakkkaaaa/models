#!/usr/bin/env bash
# Runs a shell command on a Colab session through `colab exec` (Python subprocess), for when
# `colab ssh` is refused (HTTP 403). Usage: colab/rx.sh SESSION 'COMMAND' [TIMEOUT_S]
set -uo pipefail
S="$1"; CMD="$2"; T="${3:-600}"
COLAB="${COLAB:-colab}"
f=$(mktemp -t rx).py
python3 - "$CMD" > "$f" <<'PY'
import sys
print("import subprocess, sys")
print(f"r = subprocess.run({sys.argv[1]!r}, shell=True, capture_output=True, text=True, executable='/bin/bash')")
print("print(r.stdout[-20000:], end=''); print(r.stderr[-4000:], end='', file=sys.stderr); print(f'[exit {r.returncode}]')")
PY
# hard limit: `colab exec` can hang past its own --timeout when the connection stalls
perl -e 'alarm shift; exec @ARGV' $((T + 60)) "$COLAB" exec -s "$S" -f "$f" --timeout "$T" < /dev/null
rc=$?; rm -f "$f"; exit $rc

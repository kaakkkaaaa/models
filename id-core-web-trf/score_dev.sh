#!/usr/bin/env bash
# Scores a trained trf model on the dev sets, as trained (spaCy's default tokenizer) and wrapped in
# id_core_web_sm's tokenizer, lemma fallback and rules v0.2: the dev commands of id-core-web-sm's
# seeds-quickstart (docs/15), so the scores compare with pipe-sm061 there (= id_core_web_sm 0.6.1).
# Usage (from id-core-web-trf): ./score_dev.sh MODEL TAG    e.g. ./score_dev.sh training/trf-s0/model-best step11400
# Output: metrics/dev-TAG/{ud-gsd-dev,ner-llm-dev,ner-human-dev}-{trf,trfw}.json
set -euo pipefail
cd "$(dirname "$0")"
SRC="$1"; TAG="$2"
W=training/eval-$TAG; M=metrics/dev-$TAG
mkdir -p "$W" "$M"
rm -rf "$W/trf"; cp -R "$SRC" "$W/trf"  # a copy, so a checkpoint replaced while scoring does not matter
PY=(uv run --project ../id-core-web-sm --with "spacy-transformers==2.0.3" python)
"${PY[@]}" scripts/wrap_quickstart.py "$W/trf" ../id-core-web-sm/training/seeds/ud-lem-s0/model-best "$W/trfw" \
  --lemma-data corpus/lemma/lemma_data.json --rules-conventions v0.2
for v in trf trfw; do
  "${PY[@]}" -m spacy evaluate "$W/$v" corpus/ud/gsd-dev.udcase.spacy --code scripts/assemble.py --output "$M/ud-gsd-dev-$v.json"
  "${PY[@]}" scripts/evaluate_ner.py "$W/$v" "$M/ner-llm-dev-$v.json" corpus/ner18-exp2/dev/ner18-dev.spacy
  "${PY[@]}" scripts/evaluate_ner.py "$W/$v" "$M/ner-human-dev-$v.json" corpus/ner/nergrit-dev.spacy \
    corpus/ner/nerui-dev.spacy corpus/ner/nerugm-dev.spacy corpus/ner/nerp-dev.prepared.spacy \
    --collapse GPE=PLACE,LOC=PLACE,FAC=PLACE --keep PERSON,ORG,PLACE
done
echo "done: $M"

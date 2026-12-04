#!/usr/bin/env bash
# Builds id_core_web_trf VERSION from a trained trf model and scores it once on the frozen tests,
# with the same commands as id_core_web_sm 0.6.1 (id-core-web-sm/project.yml, release-0.6.1).
# The trained model (spaCy's default tokenizer) is wrapped in id_core_web_sm's UD-style tokenizer,
# lemma fallback and rules v0.2 (scripts/wrap_quickstart.py), as `pipe-qsw` in docs/15.
# Usage (from id-core-web-trf): ./release.sh MODEL VERSION    e.g. ./release.sh training/trf-s0/model-best 0.1.0
set -euo pipefail
cd "$(dirname "$0")"
MODEL="$1"; V="$2"
OUT="training/id_core_web_trf-$V"; M="metrics/v$V"
PY=(uv run --project ../id-core-web-sm --with "spacy-transformers==2.0.3" python)
mkdir -p "$M"

"${PY[@]}" scripts/wrap_quickstart.py "$MODEL" ../id-core-web-sm/training/seeds/ud-lem-s0/model-best "$OUT" \
  --lemma-data corpus/lemma/lemma_data.json --rules-conventions v0.2
"${PY[@]}" - "$OUT" "$V" <<'EOF'
import json, sys
from pathlib import Path
out, version = Path(sys.argv[1]), sys.argv[2]
meta = json.loads((out / "meta.json").read_text())
sm = json.loads(Path("../id-core-web-sm/training/id_core_web_sm-0.6.1/meta.json").read_text())
meta.update(
    name="core_web_trf", version=version, spacy_version=sm["spacy_version"],
    description="Indonesian transformer pipeline modelled on en_core_web_trf: indolem/indobert-base-uncased, "
                "UD-style tokenizer, morphologizer, lemmatizer, parser, ner and rule-based entities (labels: "
                + ", ".join(sorted(meta["labels"]["ner"])) + ").",
    license=sm["license"],
    sources=[s for s in sm["sources"] if "pretraining" not in s["name"]]
            + [{"name": "indolem/indobert-base-uncased (IndoLEM, Koto et al. 2020)", "license": "MIT"}],
)
(out / "meta.json").write_text(json.dumps(meta, indent=2, ensure_ascii=False))
print(meta["name"], meta["version"], meta["pipeline"])
EOF

for t in gsd csui pud; do
  "${PY[@]}" -m spacy evaluate "$OUT" corpus/ud/$t-test.spacy --code scripts/assemble.py --output "$M/pipeline-$t-test.json"
done
"${PY[@]}" scripts/evaluate_lemma.py "$OUT" "$M/pipeline-lemma.json" corpus/ud/gsd-test.spacy corpus/ud/csui-test.spacy corpus/ud/pud-test.spacy
"${PY[@]}" scripts/evaluate_ner.py "$OUT" "$M/pipeline-ner-collapsed.json" corpus/ner/nergrit-test.spacy \
  corpus/ner/nerui-test.spacy corpus/ner/nerugm-test.spacy corpus/ner/singgalang-gold-test.spacy \
  corpus/ner/nerp-test.truecased.spacy --collapse GPE=PLACE,LOC=PLACE,FAC=PLACE --keep PERSON,ORG,PLACE
"${PY[@]}" scripts/evaluate_ner.py "$OUT" "$M/pipeline-ner18-test.json" corpus/ner/ner18-test.spacy
"${PY[@]}" scripts/evaluate_ner.py "$OUT" "$M/pipeline-ner18-test-pud.json" corpus/ner/ner18-test-pud.spacy
"${PY[@]}" scripts/evaluate_ner.py "$OUT" "$M/pipeline-ner18-dev.json" corpus/ner18-exp2/dev/ner18-dev.spacy
"${PY[@]}" scripts/evaluate_ner.py "$OUT" "$M/pipeline-silverdev.json" corpus/ner18/silverdev.spacy
"${PY[@]}" scripts/evaluate_ner.py "$OUT" "$M/pipeline-human-dev.json" corpus/ner/nergrit-dev.spacy \
  corpus/ner/nerui-dev.spacy corpus/ner/nerugm-dev.spacy corpus/ner/nerp-dev.prepared.spacy \
  --collapse GPE=PLACE,LOC=PLACE,FAC=PLACE --keep PERSON,ORG,PLACE
echo "done: $OUT, $M"

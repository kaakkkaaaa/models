"""Writes the model-index front matter of model-card/README.md from metrics/vVERSION (the frozen test scores).

Usage (from id-core-web-trf): python model-card/make_index.py VERSION
Replaces everything between the first two `---` lines of model-card/README.md.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

V = sys.argv[1]
M = Path(f"metrics/v{V}")
CARD = Path("model-card/README.md")
LABELS = ["PERSON", "NORP", "FAC", "ORG", "GPE", "LOC", "PRODUCT", "EVENT", "WORK_OF_ART", "LAW", "LANGUAGE",
          "DATE", "TIME", "PERCENT", "MONEY", "QUANTITY", "ORDINAL", "CARDINAL"]


def j(name: str) -> dict:
    return json.loads((M / name).read_text())


def result(task: str, dtype: str, dname: str, metrics: list[tuple[str, float, str]]) -> list[str]:
    out = ["  - task:", "      type: token-classification", f"      name: {task}", "    dataset:",
           f"      type: {dtype}", f"      name: {dname}", "    metrics:"]
    for mtype, value, mname in metrics:
        out += [f"    - type: {mtype}", f"      value: {value:.4f}", f"      name: {mname}"]
    return out


lines = ["---", "language:", "- id", "license: cc-by-nc-sa-4.0", "library_name: spacy",
         "pipeline_tag: token-classification", "tags:", "- spacy", "- token-classification", "- dependency-parsing",
         "- pos-tagging", "- lemmatization", "- ner", "- transformers", "base_model: indolem/indobert-base-uncased",
         "model-index:", "- name: id_core_web_trf", "  results:"]
lemma = j("pipeline-lemma.json")
for t, name in (("gsd", "GSD"), ("csui", "CSUI"), ("pud", "PUD")):
    d = j(f"pipeline-{t}-test.json")
    ds = ("universal_dependencies", f"UD Indonesian-{name} r2.19 (test)")
    lines += result("POS (UPOS)", *ds, [("accuracy", d["pos_acc"], "UPOS accuracy")])
    lines += result("Morphological features", *ds, [("accuracy", d["morph_acc"], "Feats accuracy")])
    lines += result("Lemmatization", *ds, [("accuracy", d["lemma_acc"], "Lemma accuracy"),
                                           ("accuracy", lemma[f"{t}-test"]["lemma_acc_ci"],
                                            "Lemma accuracy (case-insensitive)")])
    lines += result("Dependency parsing", *ds, [("uas", d["dep_uas"], "UAS"), ("las", d["dep_las"], "LAS")])
    lines += result("Sentence segmentation", *ds, [("f1", d["sents_f"], "Sentence F1")])
ner = j("pipeline-ner-collapsed.json")
for key, dtype, dname in (("nerui-test", "indolem/nerui", "NER UI (IndoLEM, fold 01 test)"),
                          ("nerugm-test", "indolem/nerugm", "NER UGM (IndoLEM, fold 01 test)"),
                          ("nergrit-test", "indonlp/indonlu-nergrit", "NERGRIT (IndoNLU test)"),
                          ("singgalang-gold-test", "ialfina/ner-dataset-modified-dee",
                           "Luthfi et al. (2014) Wikipedia gold standard"),
                          ("nerp-test.truecased", "indonlp/indonlu-nerp", "NERP (IndoNLU test, truecased)")):
    d = ner[key]
    lines += result("NER (PERSON/ORG/PLACE)", dtype, dname, [("precision", d["ents_p"], "NER precision"),
                                                             ("recall", d["ents_r"], "NER recall"),
                                                             ("f1", d["ents_f"], "NER F1")])


def ner18(d: dict, suffix: str = "") -> list[tuple[str, float, str]]:
    per = d["ents_per_type"]
    return ([("precision", d["ents_p"], f"NER precision, all labels{suffix}"),
             ("recall", d["ents_r"], f"NER recall, all labels{suffix}"),
             ("f1", d["ents_f"], f"NER F1, all labels{suffix}")]
            + [("f1", per[k]["f"], f"{k} F1{suffix}") for k in LABELS if k in per])


task = "NER, 18 OntoNotes labels (LLM-annotated test set, not human-verified)"
lines += result(task, "ner18-test", "'NER-18 test: UD Indonesian-GSD and -CSUI r2.19 test sentences (931), "
                "annotated by an LLM, not human-verified'", ner18(j("pipeline-ner18-test.json")["ner18-test"]))
lines += result(task, "ner18-test-pud", "'NER-18 test, batch 3: UD Indonesian-PUD r2.19 test sentences (1,000, "
                "translated), annotated by an LLM, not human-verified'",
                ner18(j("pipeline-ner18-test-pud.json")["ner18-test-pud"]))
lines += result("NER, 18 OntoNotes labels (silver dev, not a test set)", "silver-dev",
                "'Silver dev set (1,362 sentences): gold PERSON/ORG/place spans plus rule and LLM labels, "
                "not human-annotated'", ner18(j("pipeline-silverdev.json")["silverdev"], " (silver)"))
lines.append("---")
text = CARD.read_text()
body = text.split("---\n", 2)[2] if text.startswith("---\n") else text
CARD.write_text("\n".join(lines) + "\n" + body)
print(f"{CARD}: {len(lines)} front-matter lines")

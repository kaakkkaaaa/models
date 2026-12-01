"""Train, assemble and evaluate a model with several random seeds, and report
the mean and standard deviation, so that differences can be told apart from
run-to-run noise.

Usage:
  python scripts/seed_runs.py train NAME CONFIG TRAIN DEV [--seeds 0 1 2] [--jobs 3] [--reuse SEED=DIR ...] [--init-tok2vec BIN]
                                [--vectors DIR]
      spacy train CONFIG once per seed -> training/seeds/NAME-sSEED.
      --init-tok2vec starts tok2vec from `spacy pretrain` weights.
      --vectors sets [paths] vectors (static word vectors from `spacy init vectors`; *-md configs).
      --reuse links an existing run (same data, config and seed) instead of training it.
  python scripts/seed_runs.py assemble NAME UD_NAME NER_NAME [--seeds 0 1 2] [--lemma-data JSON] [--senter SENTER_NAME]
      scripts/assemble.py --with-idn: UD_NAME-sSEED + NER_NAME-sSEED -> NAME-sSEED
      (--lemma-data adds the id_lemma_fallback component; --senter puts SENTER_NAME-sSEED's
      standalone senter before the parser).
  python scripts/seed_runs.py evaluate NAME [--seeds 0 1 2] [--jobs 3]
      Frozen tests (UD: GSD/CSUI/PUD; NER: the five sets, scored as
      PERSON/ORG/PLACE; the NER-18 test, all 18 labels, if built) and the silver
      dev set -> metrics/seeds/NAME-sSEED.json.
      UD sets also get a case-insensitive lemma accuracy (scripts/evaluate_lemma.py).
  python scripts/seed_runs.py lemma-ci NAME [--seeds 0 1 2]
      Adds the case-insensitive lemma accuracy to existing metrics/seeds/NAME-sSEED.json.
  python scripts/seed_runs.py summarize OUT.md NAME [NAME ...] [--seeds 0 1 2]
      Mean ± standard deviation per metric, one column per NAME.

A run whose output already exists is skipped, so an interrupted call can be
re-run.
"""

from __future__ import annotations

import argparse
import json
import os
import statistics
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

PY = sys.executable
RUNS = Path("training/seeds")
METRICS = Path("metrics/seeds")
LOGS = Path("logs/seeds")
UD_TESTS = {"gsd": "corpus/ud/gsd-test.spacy", "csui": "corpus/ud/csui-test.spacy", "pud": "corpus/ud/pud-test.spacy"}
NER_TESTS = ["corpus/ner/nergrit-test.spacy", "corpus/ner/nerui-test.spacy", "corpus/ner/nerugm-test.spacy",
             "corpus/ner/singgalang-gold-test.spacy", "corpus/ner/nerp-test.truecased.spacy"]
SILVER_DEV = "corpus/ner18/silverdev.spacy"
NER18_TEST = "corpus/ner/ner18-test.spacy"  # Claude-annotated, not human-verified (docs/11)
UD_KEYS = {"pos_acc": "UPOS", "morph_acc": "Feats", "lemma_acc": "Lemma", "lemma_acc_ci": "Lemma (case-insensitive)",
           "dep_uas": "UAS", "dep_las": "LAS", "sents_f": "Sent F"}
NER_NAMES = {"nergrit-test": "NERGRIT", "nerui-test": "NER UI", "nerugm-test": "NER UGM",
             "singgalang-gold-test": "Luthfi Wikipedia gold", "nerp-test.truecased": "NERP (truecased)"}
SILVER_LABELS = ["PERSON", "ORG", "GPE", "LOC", "FAC", "NORP", "PRODUCT", "EVENT", "WORK_OF_ART", "LAW",
                 "LANGUAGE", "DATE", "TIME", "PERCENT", "MONEY", "QUANTITY", "ORDINAL", "CARDINAL"]


def run(cmd: list[str], log: Path) -> None:
    log.parent.mkdir(parents=True, exist_ok=True)
    env = {**os.environ, "OMP_NUM_THREADS": os.environ.get("OMP_NUM_THREADS", "3")}
    with open(log, "w") as fh:
        r = subprocess.run(cmd, stdout=fh, stderr=subprocess.STDOUT, env=env)
    if r.returncode:
        raise SystemExit(f"failed ({r.returncode}): {' '.join(cmd)}\n  see {log}")


def train(a) -> None:
    if a.init_tok2vec:
        from spacy.util import load_config

        # spaCy loads [initialize] init_tok2vec only when [pretraining] is filled in;
        # with an empty section it ignores the weights without a warning.
        if not load_config(a.config, interpolate=False).get("pretraining"):
            raise SystemExit(f"{a.config} has an empty [pretraining] section; --init-tok2vec would be ignored")
    reuse = dict(kv.split("=", 1) for kv in a.reuse)
    jobs = []
    for s in a.seeds:
        out = RUNS / f"{a.name}-s{s}"
        if (out / "model-best").exists():
            print(f"exists  {out}")
        elif str(s) in reuse:
            out.parent.mkdir(parents=True, exist_ok=True)
            out.symlink_to(Path(reuse[str(s)]).resolve(), target_is_directory=True)
            print(f"reused  {out} -> {reuse[str(s)]}")
        else:
            jobs.append((s, out))

    def one(job):
        s, out = job
        print(f"train   {out}", flush=True)
        run([PY, "-m", "spacy", "train", a.config, "--code", "scripts/id_tokenizer.py", "--output", str(out),
             "--paths.train", a.train, "--paths.dev", a.dev, "--system.seed", str(s), "--gpu-id", "-1",
             *(["--paths.init_tok2vec", a.init_tok2vec] if a.init_tok2vec else []),
             *(["--paths.vectors", a.vectors] if a.vectors else [])],
            LOGS / f"train-{a.name}-s{s}.log")
        print(f"done    {out}", flush=True)

    with ThreadPoolExecutor(a.jobs) as ex:
        list(ex.map(one, jobs))


def assemble(a) -> None:
    for s in a.seeds:
        out = RUNS / f"{a.name}-s{s}"
        if (out / "meta.json").exists():
            print(f"exists  {out}")
            continue
        run([PY, "scripts/assemble.py", str(RUNS / f"{a.ud}-s{s}" / "model-best"),
             str(RUNS / f"{a.ner}-s{s}" / "model-best"), str(out), "--with-idn",
             *(["--lemma-data", a.lemma_data] if a.lemma_data else []),
             *(["--senter", str(RUNS / f"{a.senter}-s{s}" / "model-best")] if a.senter else [])],
            LOGS / f"assemble-{a.name}-s{s}.log")
        print(f"built   {out}")


def lemma_ci(model: Path, tmp: Path, log: Path) -> dict:
    tests = list(UD_TESTS.values())
    run([PY, "scripts/evaluate_lemma.py", str(model), str(tmp / "lemma.json"), *tests], log)
    d = json.loads((tmp / "lemma.json").read_text())
    return {k: d[Path(t).stem]["lemma_acc_ci"] for k, t in UD_TESTS.items()}


def add_lemma_ci(a) -> None:
    for s in a.seeds:
        out = METRICS / f"{a.name}-s{s}.json"
        res = json.loads(out.read_text())
        tmp = METRICS / "tmp" / f"{a.name}-s{s}"
        tmp.mkdir(parents=True, exist_ok=True)
        for k, v in lemma_ci(RUNS / f"{a.name}-s{s}", tmp, LOGS / f"eval-{a.name}-s{s}-lemma.log").items():
            res["ud"][k]["lemma_acc_ci"] = v
        out.write_text(json.dumps(res, indent=2))
        print(f"lemma-ci {out}", flush=True)


def evaluate(a) -> None:
    def one(s):
        model = RUNS / f"{a.name}-s{s}"
        out = METRICS / f"{a.name}-s{s}.json"
        if out.exists():
            print(f"exists  {out}")
            return
        tmp = METRICS / "tmp" / f"{a.name}-s{s}"
        tmp.mkdir(parents=True, exist_ok=True)
        res = {"ud": {}, "ner": {}, "silverdev": {}}
        for k, test in UD_TESTS.items():
            run([PY, "-m", "spacy", "evaluate", str(model), test, "--code", "scripts/assemble.py",
                 "--output", str(tmp / f"ud-{k}.json")], LOGS / f"eval-{a.name}-s{s}-{k}.log")
            d = json.loads((tmp / f"ud-{k}.json").read_text())
            res["ud"][k] = {m: d.get(m) for m in UD_KEYS}
        for k, v in lemma_ci(model, tmp, LOGS / f"eval-{a.name}-s{s}-lemma.log").items():
            res["ud"][k]["lemma_acc_ci"] = v
        run([PY, "scripts/evaluate_ner.py", str(model), str(tmp / "ner.json"), *NER_TESTS,
             "--collapse", "GPE=PLACE,LOC=PLACE,FAC=PLACE", "--keep", "PERSON,ORG,PLACE"],
            LOGS / f"eval-{a.name}-s{s}-ner.log")
        res["ner"] = {k: v["ents_f"] for k, v in json.loads((tmp / "ner.json").read_text()).items()}
        run([PY, "scripts/evaluate_ner.py", str(model), str(tmp / "silverdev.json"), SILVER_DEV],
            LOGS / f"eval-{a.name}-s{s}-silverdev.log")
        sd = json.loads((tmp / "silverdev.json").read_text())["silverdev"]
        res["silverdev"] = {"ALL": sd["ents_f"], **{k: v["f"] for k, v in (sd["ents_per_type"] or {}).items()}}
        if Path(NER18_TEST).exists():
            run([PY, "scripts/evaluate_ner.py", str(model), str(tmp / "ner18.json"), NER18_TEST],
                LOGS / f"eval-{a.name}-s{s}-ner18.log")
            t = json.loads((tmp / "ner18.json").read_text())["ner18-test"]
            res["ner18"] = {"ALL": t["ents_f"], **{k: v["f"] for k, v in (t["ents_per_type"] or {}).items()}}
        out.write_text(json.dumps(res, indent=2))
        print(f"scored  {out}", flush=True)

    METRICS.mkdir(parents=True, exist_ok=True)
    with ThreadPoolExecutor(a.jobs) as ex:
        list(ex.map(one, a.seeds))


def summarize(a) -> None:
    data = {n: [json.loads((METRICS / f"{n}-s{s}.json").read_text()) for s in a.seeds] for n in a.names}

    def cell(vals):
        vals = [100 * v for v in vals if v is not None]
        if not vals:
            return "–"
        sd = statistics.stdev(vals) if len(vals) > 1 else 0.0
        return f"{statistics.mean(vals):.2f} ± {sd:.2f}"

    head = "| | " + " | ".join(a.names) + " |\n|---|" + "---:|" * len(a.names) + "\n"
    lines = [f"Mean ± standard deviation over seeds {', '.join(map(str, a.seeds))}; all scores in %.\n"]
    for k in UD_TESTS:
        lines.append(f"\n### UD {k.upper()} test (raw text)\n\n" + head)
        for m, label in UD_KEYS.items():
            lines.append(f"| {label} | " + " | ".join(cell([r['ud'][k][m] for r in data[n]]) for n in a.names) + " |\n")
    lines.append("\n### NER frozen tests (scored as PERSON/ORG/PLACE)\n\n" + head)
    for k, label in NER_NAMES.items():
        lines.append(f"| {label} | " + " | ".join(cell([r['ner'].get(k) for r in data[n]]) for n in a.names) + " |\n")
    lines.append("\n### NER-18 test (18 labels; Claude-annotated, not human-verified)\n\n" + head)
    for k in ["ALL", *SILVER_LABELS]:
        lines.append(f"| {k} | " + " | ".join(cell([r.get('ner18', {}).get(k) for r in data[n]]) for n in a.names) + " |\n")
    lines.append("\n### Silver dev (a development guide, not a result)\n\n" + head)
    for k in ["ALL", *SILVER_LABELS]:
        lines.append(f"| {k} | " + " | ".join(cell([r['silverdev'].get(k) for r in data[n]]) for n in a.names) + " |\n")
    Path(a.out).write_text("".join(lines))
    print("".join(lines))


def main() -> None:
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("train")
    p.add_argument("name"); p.add_argument("config"); p.add_argument("train"); p.add_argument("dev")
    p.add_argument("--reuse", nargs="*", default=[])
    p.add_argument("--init-tok2vec", help="pretrained tok2vec weights (spacy pretrain output)")
    p.add_argument("--vectors", help="static word vectors directory (spacy init vectors output)")
    p = sub.add_parser("assemble")
    p.add_argument("name"); p.add_argument("ud"); p.add_argument("ner")
    p.add_argument("--lemma-data")
    p.add_argument("--senter")
    p = sub.add_parser("evaluate")
    p.add_argument("name")
    p = sub.add_parser("lemma-ci")
    p.add_argument("name")
    p = sub.add_parser("summarize")
    p.add_argument("out"); p.add_argument("names", nargs="+")
    for p in sub.choices.values():
        p.add_argument("--seeds", nargs="+", type=int, default=[0, 1, 2])
        p.add_argument("--jobs", type=int, default=3)
    a = ap.parse_args()
    {"train": train, "assemble": assemble, "evaluate": evaluate, "lemma-ci": add_lemma_ci,
     "summarize": summarize}[a.cmd](a)


if __name__ == "__main__":
    main()

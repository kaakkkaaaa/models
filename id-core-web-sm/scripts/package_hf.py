"""Package the assembled pipeline as a pip wheel and push it to the Hugging Face Hub.

Usage:
  python scripts/package_hf.py build PIPELINE_DIR VERSION [GSD_TEST_JSON] [--name core_news_sm]
      Writes the GSD test results (default metrics/phase2/pipeline-gsd-test.json)
      into meta.json, builds
      packages/id_core_news_sm-VERSION/ and its wheel (custom tokenizer and
      rule code bundled with --code).
  python scripts/package_hf.py push PIPELINE_DIR VERSION REPO_ID MODEL_CARD.md [--name core_news_sm]
      Replaces the repo contents with the pipeline files, the wheel and the
      model card. Versioned wheels of earlier releases found in packages/ are
      kept, so their install links keep working (all versions also stay in
      the repo's git history). The repo is created if it does not exist, with the
      same visibility as firqaaa/id_core_news_sm.

--name: the package name without the language prefix (core_news_sm, core_news_md).
Paths are relative to the folder the script is run from (id-core-web-sm or
id-core-web-md), whose scripts/ holds the bundled code.
"""

from __future__ import annotations

import json
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path.cwd()
CODE = "scripts/id_tokenizer.py,scripts/id_rules.py,scripts/id_lemma.py"


def build(pipeline: Path, version: str, perf: str = "metrics/phase2/pipeline-gsd-test.json",
          name: str = "core_news_sm") -> Path:
    meta_path = pipeline / "meta.json"
    meta = json.loads(meta_path.read_text())
    meta["name"] = name
    meta["version"] = version
    # Frozen GSD test results of this exact pipeline (written by evaluate step before packaging)
    perf_file = ROOT / perf
    if perf_file.exists():
        perf = json.loads(perf_file.read_text())
        meta["performance"] = {k: v for k, v in perf.items() if isinstance(v, (int, float)) and k != "speed"}
    meta_path.write_text(json.dumps(meta, indent=2, ensure_ascii=False))
    out = ROOT / "packages"
    out.mkdir(exist_ok=True)
    subprocess.run([sys.executable, "-m", "spacy", "package", str(pipeline), str(out), "--code", CODE,
                    "--name", name, "--version", version, "--build", "wheel", "--force"], check=True,
                   cwd=ROOT)
    pkg = out / f"id_{name}-{version}"
    wheels = list((pkg / "dist").glob("*.whl"))
    print(f"package: {pkg}\nwheel: {wheels}")
    return pkg


def push(pipeline: Path, version: str, repo: str, card: Path, name: str = "core_news_sm") -> None:
    from huggingface_hub import HfApi

    pkg = ROOT / "packages" / f"id_{name}-{version}"
    wheel = next((pkg / "dist").glob("*.whl"))
    staging = ROOT / "packages" / "hf-upload"
    if staging.exists():
        shutil.rmtree(staging)
    shutil.copytree(pipeline, staging)
    shutil.copy(wheel, staging / wheel.name)  # PEP 427 name with the version: id_NAME-X.Y.Z-py3-none-any.whl
    if name == "core_news_sm":
        shutil.copy(wheel, staging / "id_core_news_sm-any-py3-none-any.whl")  # old-style name, kept for old links
    for old in sorted((ROOT / "packages").glob(f"id_{name}-*/dist/id_{name}-*-py3-none-any.whl")):
        if old.name != wheel.name:
            shutil.copy(old, staging / old.name)
    for f in CODE.split(","):
        shutil.copy(ROOT / f, staging / Path(f).name)  # so the folder can be loaded without the wheel
    shutil.copy(card, staging / "README.md")
    api = HfApi()
    if not api.repo_exists(repo):
        private = api.model_info("firqaaa/id_core_news_sm").private
        api.create_repo(repo, repo_type="model", private=private)
    commit = api.upload_folder(repo_id=repo, folder_path=str(staging), delete_patterns="*",
                               commit_message=f"Release id_{name} {version}")
    print(commit)


if __name__ == "__main__":
    args = sys.argv[1:]
    name = "core_news_sm"
    if "--name" in args:
        i = args.index("--name")
        name = args[i + 1]
        args = args[:i] + args[i + 2:]
    cmd = args[0]
    if cmd == "build":
        build(Path(args[1]), args[2], *args[3:4], name=name)
    else:
        push(Path(args[1]), args[2], args[3], Path(args[4]), name=name)

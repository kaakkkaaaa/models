"""Package the assembled pipeline as a pip wheel and push it to the Hugging Face Hub.

Usage:
  python scripts/package_hf.py build PIPELINE_DIR VERSION [GSD_TEST_JSON]
      Writes the GSD test results (default metrics/phase2/pipeline-gsd-test.json)
      into meta.json, builds
      packages/id_core_news_sm-VERSION/ and its wheel (custom tokenizer and
      rule code bundled with --code).
  python scripts/package_hf.py push PIPELINE_DIR VERSION REPO_ID MODEL_CARD.md
      Replaces the repo contents with the pipeline files, the wheel and the
      model card. Versioned wheels of earlier releases found in packages/ are
      kept, so their install links keep working (all versions also stay in
      the repo's git history).
"""

from __future__ import annotations

import json
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CODE = "scripts/id_tokenizer.py,scripts/id_rules.py,scripts/id_lemma.py"


def build(pipeline: Path, version: str, perf: str = "metrics/phase2/pipeline-gsd-test.json") -> Path:
    meta_path = pipeline / "meta.json"
    meta = json.loads(meta_path.read_text())
    meta["name"] = "core_news_sm"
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
                    "--name", "core_news_sm", "--version", version, "--build", "wheel", "--force"], check=True,
                   cwd=ROOT)
    pkg = out / f"id_core_news_sm-{version}"
    wheels = list((pkg / "dist").glob("*.whl"))
    print(f"package: {pkg}\nwheel: {wheels}")
    return pkg


def push(pipeline: Path, version: str, repo: str, card: Path) -> None:
    from huggingface_hub import HfApi

    pkg = ROOT / "packages" / f"id_core_news_sm-{version}"
    wheel = next((pkg / "dist").glob("*.whl"))
    staging = ROOT / "packages" / "hf-upload"
    if staging.exists():
        shutil.rmtree(staging)
    shutil.copytree(pipeline, staging)
    shutil.copy(wheel, staging / wheel.name)  # PEP 427 name with the version: id_core_news_sm-X.Y.Z-py3-none-any.whl
    shutil.copy(wheel, staging / "id_core_news_sm-any-py3-none-any.whl")  # old-style name, kept for old links
    for old in sorted((ROOT / "packages").glob("id_core_news_sm-*/dist/id_core_news_sm-*-py3-none-any.whl")):
        if old.name != wheel.name:
            shutil.copy(old, staging / old.name)
    for f in CODE.split(","):
        shutil.copy(ROOT / f, staging / Path(f).name)  # so the folder can be loaded without the wheel
    shutil.copy(card, staging / "README.md")
    api = HfApi()
    commit = api.upload_folder(repo_id=repo, folder_path=str(staging), delete_patterns="*",
                               commit_message=f"Release id_core_news_sm {version}")
    print(commit)


if __name__ == "__main__":
    cmd = sys.argv[1]
    if cmd == "build":
        build(Path(sys.argv[2]), sys.argv[3], *sys.argv[4:5])
    else:
        push(Path(sys.argv[2]), sys.argv[3], sys.argv[4], Path(sys.argv[5]))

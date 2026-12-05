"""Write or check SHA-256 hashes of every frozen test file.

Usage:
  python scripts/freeze.py write manifests/frozen-test-sets.sha256
  python scripts/freeze.py check manifests/frozen-test-sets.sha256

The contract covers the raw test files and the exported NER-18 annotation
batch (which sentences are in the test set). Converted .spacy files are
derived from these plus the label map, so they are not hashed.
"""

from __future__ import annotations

import hashlib
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from frozen import FROZEN_NER, FROZEN_UD, ROOT  # noqa: E402


def frozen_files() -> list[str]:
    files = FROZEN_UD + FROZEN_NER
    files += sorted(str(p.relative_to(ROOT)) for p in (ROOT / "annotation/ner-test").glob("batch-*.jsonl"))
    return files


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main(mode: str, manifest: Path) -> None:
    manifest = ROOT / manifest
    if mode == "write":
        lines = [f"{sha256(ROOT / f)}  {f}" for f in frozen_files()]
        manifest.parent.mkdir(parents=True, exist_ok=True)
        manifest.write_text("\n".join(lines) + "\n")
        print(f"Froze {len(lines)} files -> {manifest}")
        return
    bad = 0
    recorded = {}
    for line in manifest.read_text().splitlines():
        digest, f = line.split("  ", 1)
        recorded[f] = digest
        if not (ROOT / f).exists():
            print(f"MISSING  {f}")
            bad += 1
        elif sha256(ROOT / f) != digest:
            print(f"CHANGED  {f}")
            bad += 1
    for f in frozen_files():
        if f not in recorded:
            print(f"UNFROZEN {f} (new frozen file not in manifest; run `freeze` deliberately)")
            bad += 1
    if bad:
        sys.exit(f"{bad} frozen test file(s) differ from {manifest}")
    print(f"All {len(recorded)} frozen test files match {manifest}")


if __name__ == "__main__":
    main(sys.argv[1], Path(sys.argv[2]))

"""Copy files into a fresh directory (spaCy reads every .spacy file in a --paths directory).

Usage: python scripts/stage_files.py OUT_DIR FILE [FILE ...]
"""

import shutil
import sys
from pathlib import Path

out = Path(sys.argv[1])
if out.exists():
    shutil.rmtree(out)
out.mkdir(parents=True)
for f in sys.argv[2:]:
    shutil.copy(f, out / Path(f).name)
print(f"{len(sys.argv) - 2} files -> {out}")

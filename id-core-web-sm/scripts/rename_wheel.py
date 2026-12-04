"""Repackage a released wheel under the id_core_web_* name, keeping every model and code file byte for byte.

Usage: python scripts/rename_wheel.py IN.whl OUT_DIR

Renames the package folder, the data folder and the .dist-info folder (id_core_news_X -> id_core_web_X),
replaces core_news_X with core_web_X in the metadata files (meta.json, README.md, METADATA,
entry_points.txt, top_level.txt) and rebuilds RECORD. The pipeline then loads as
spacy.load("id_core_web_X"). Used once, to rename the releases published as id_core_news_*.
"""

from __future__ import annotations

import base64
import hashlib
import sys
import zipfile
from pathlib import Path

OLD, NEW = "core_news_", "core_web_"
TEXT = ("meta.json", "README.md", "METADATA", "entry_points.txt", "top_level.txt")


def digest(data: bytes) -> str:
    return "sha256=" + base64.urlsafe_b64encode(hashlib.sha256(data).digest()).rstrip(b"=").decode()


def main(src: str, out_dir: str) -> Path:
    zin = zipfile.ZipFile(src)
    entries = []
    for info in zin.infolist():
        name = info.filename.replace("id_" + OLD, "id_" + NEW)
        data = zin.read(info)
        if info.filename.endswith(".dist-info/RECORD"):
            record_name = name
            continue
        if info.filename.endswith(TEXT):
            data = data.replace(OLD.encode(), NEW.encode())
        elif OLD.encode() in data:
            raise SystemExit(f"{info.filename}: contains {OLD} but is not a metadata file")
        entries.append((info, name, data))
    record = "".join(f"{n},{digest(d)},{len(d)}\n" for _, n, d in entries) + f"{record_name},,\n"
    out = Path(out_dir) / Path(src).name.replace("id_" + OLD, "id_" + NEW)
    out.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(out, "w") as zout:
        for info, name, data in entries:
            new_info = zipfile.ZipInfo(name, info.date_time)
            new_info.compress_type, new_info.external_attr = info.compress_type, info.external_attr
            zout.writestr(new_info, data)
        rec = zipfile.ZipInfo(record_name, entries[-1][0].date_time)
        rec.compress_type = zipfile.ZIP_DEFLATED
        zout.writestr(rec, record)
    print(f"{Path(src).name} -> {out}")
    return out


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])

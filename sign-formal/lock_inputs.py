import csv
import hashlib
import json
import sys
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parent
PROJECT = ROOT.parent
LOCK = ROOT / "input-lock.json"


def digest(path):
    return hashlib.file_digest(path.open("rb"), "sha256").hexdigest()


def read_csv(path):
    with path.open(encoding="utf-8", newline="") as stream:
        return list(csv.DictReader(stream))


def main():
    signs = read_csv(ROOT / "annotations.csv")
    development = read_csv(PROJECT / "sign-pilot" / "annotations.csv")
    assert len(signs) == len({s["source_image"] for s in signs}) == 20
    assert Counter(s["top_gold"] for s in signs) == {"LEFT": 10, "RIGHT": 10}
    assert all({s["top_gold"], s["bottom_gold"]} == {"LEFT", "RIGHT"} for s in signs)
    for field in ("source_image", "source_page"):
        assert not {s[field] for s in signs} & {s[field] for s in development}

    sources = [ROOT / "sources" / s["file"] for s in signs]
    dev_sources = [PROJECT / "sign-pilot" / "sources" / s["file"] for s in development]
    assert not {digest(path) for path in sources} & {digest(path) for path in dev_sources}

    manifest = read_csv(ROOT / "manifest.csv")
    assert len(manifest) == len({row["sample_id"] for row in manifest}) == 80
    inputs = {ROOT / row[level] for row in manifest for level in ("full", "half", "quarter")}
    assert len(inputs) == 60
    for sign in signs:
        dimensions = []
        for level in ("full", "half", "quarter"):
            with Image.open(ROOT / "images" / f"{sign['sign_id']}-{level}.png") as frame:
                dimensions.append(frame.size)
        assert len(set(dimensions)) == 1
    paths = inputs.union(sources, [ROOT / name for name in ("annotations.csv", "manifest.csv", "PROTOCOL.md")],
                         [PROJECT / name for name in ("sign-pilot/annotations.csv", "sign-pilot/build.py",
                                                     "sign-pilot/score_signs.py", "pilot/evaluate.py",
                                                     "pilot/run.ps1", "sign-formal/lock_inputs.py")])
    hashes = {path.relative_to(PROJECT).as_posix(): digest(path) for path in sorted(paths)}
    if sys.argv[1:] == ["--check"]:
        if hashes != json.loads(LOCK.read_text(encoding="utf-8"))["sha256"]:
            raise SystemExit("Frozen input hashes changed.")
        print(f"Verified {len(hashes)} frozen inputs.")
    else:
        with LOCK.open("x", encoding="utf-8") as stream:
            json.dump({"frozen_utc": datetime.now(timezone.utc).isoformat(), "sha256": hashes}, stream, indent=2)
            stream.write("\n")
        print(f"Frozen {len(hashes)} files, 20 photos, 80 prompts, 240 requests.")


if __name__ == "__main__":
    main()


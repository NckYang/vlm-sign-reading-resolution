"""List previously unused tactile-paving images in archive order for review."""
import argparse
import io
import json
import tarfile
from pathlib import Path, PurePosixPath

from PIL import Image, ImageDraw, ImageOps

WORKSPACE = Path(__file__).resolve().parent.parent
CACHE = WORKSPACE / ".hw3-runtime" / "formal-candidates"


def list_candidates(images, annotations, cap):
    prior = json.loads((WORKSPACE/"pilot/placements.json").read_text())["sources"]
    excluded = {source["member"] for source in prior}
    excluded.update(json.loads(
        (WORKSPACE/"preview-v2/development/backgrounds/members.json").read_text()
    ).values())
    with tarfile.open(annotations, "r:gz") as labels:
        eligible = {
            PurePosixPath(member.name).stem
            for member in labels if member.isfile() and member.name.startswith("labels/val/")
            and any(row.startswith(b"4 ") for row in labels.extractfile(member).read().splitlines())
        }
    CACHE.mkdir(exist_ok=True)
    members = {}
    with tarfile.open(images) as archive:
        try:
            for member in archive:
                if len(members) == cap:
                    break
                if (not member.isfile() or member.name in excluded
                        or PurePosixPath(member.name).stem not in eligible):
                    continue
                data = archive.extractfile(member).read()
                image = ImageOps.exif_transpose(Image.open(io.BytesIO(data)))
                image.load()
                key = f"c{len(members)+1:03d}"
                (CACHE/f"{key}.jpg").write_bytes(data)
                members[key] = member.name
        except (tarfile.ReadError, EOFError):
            # The archive may still be streaming when the reviewer starts.
            pass
    (CACHE/"members.json").write_text(json.dumps(members, indent=2))
    keys = list(members)
    for start in range(0, len(keys), 35):
        sheet = Image.new("RGB", (1260, 900), "white")
        draw = ImageDraw.Draw(sheet)
        for index, key in enumerate(keys[start:start+35]):
            image = ImageOps.exif_transpose(Image.open(CACHE/f"{key}.jpg")).convert("RGB")
            image.thumbnail((173, 153))
            x, y = index % 7 * 180, index // 7 * 180
            sheet.paste(image, (x,y))
            draw.text((x+4,y+156), key, fill="black")
        sheet.save(CACHE/f"gallery-{start//35+1}.jpg", quality=91)
    print(f"Candidate count: {len(members)}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("images", type=Path)
    parser.add_argument("annotations", type=Path)
    parser.add_argument("--cap", type=int, default=140)
    args = parser.parse_args()
    list_candidates(args.images, args.annotations, args.cap)

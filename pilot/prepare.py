"""Render the frozen, manually placed pilot pairs from GuideCaneOD backgrounds."""
import argparse
import csv
import hashlib
import io
import json
import tarfile
from pathlib import Path

from PIL import Image, ImageDraw, ImageOps

ROOT = Path(__file__).resolve().parent
SIZE = 768


def extract(archive):
    images = ROOT / "backgrounds"
    images.mkdir(exist_ok=True)
    sources = json.loads((ROOT / "placements.json").read_text(encoding="utf-8"))["sources"]
    wanted = {item["member"]: item for item in sources}
    with tarfile.open(archive, mode="r|") as stream:
        for member in stream:
            if member.name not in wanted:
                continue
            item = wanted.pop(member.name)
            content = stream.extractfile(member).read()
            if hashlib.sha256(content).hexdigest() != item["sha256"]:
                raise ValueError(f"Background checksum mismatch: {member.name}")
            (images / f'{item["id"]}.jpg').write_bytes(content)
            if not wanted:
                return
    raise ValueError(f"Missing archive members: {list(wanted)}")


def place_cone(image, x, y, height):
    # Draw at 3x resolution and use exactly the same sprite in both positions.
    scale = 3
    h = round(height * scale)
    w = round(h * 0.74)
    overlay = Image.new("RGBA", (w, h + 10 * scale))
    draw = ImageDraw.Draw(overlay)
    cx = w / 2
    draw.ellipse((0, h - h * .16, w - 1, h + h * .05), fill=(21, 18, 14, 55))
    draw.polygon([(w*.12,h*.81),(w*.87,h*.81),(w*.98,h*.94),(w*.90,h*.99),
                  (w*.10,h*.99),(w*.02,h*.94)], fill=(50, 49, 48, 255))
    draw.polygon([(cx-w*.055,h*.035),(cx+w*.055,h*.035),(w*.76,h*.84),
                  (w*.64,h*.89),(w*.36,h*.89),(w*.24,h*.84)], fill=(235, 100, 24, 255))
    draw.polygon([(cx,h*.035),(cx+w*.055,h*.035),(w*.76,h*.84),
                  (w*.64,h*.89)], fill=(195, 70, 17, 255))
    for top,bottom in ((.32,.44),(.58,.70)):
        def edges(t):
            delta = w * (.055 + .205 * (t - .035) / .805)
            return cx - delta, cx + delta
        a,b = edges(top)
        c,d = edges(bottom)
        draw.polygon([(a,h*top),(b,h*top),(d,h*bottom),(c,h*bottom)],
                     fill=(227, 226, 211, 255))
    overlay = overlay.resize((round(w/scale), round((h+10*scale)/scale)), Image.Resampling.LANCZOS)
    left = round(x - overlay.width / 2)
    top = round(y - height)
    result = image.copy()
    result.paste(overlay, (left, top), overlay)
    return result, [left, top + 1, left + overlay.width - 1, round(y)]


def prepare():
    spec = json.loads((ROOT / "placements.json").read_text(encoding="utf-8"))
    sources = {s["id"]: s for s in spec["sources"]}
    output = ROOT / "images"
    output.mkdir(exist_ok=True)
    records = []
    for pair in spec["pairs"]:
        scene = pair["scene"]
        content = (ROOT / "backgrounds" / f"{scene}.jpg").read_bytes()
        if hashlib.sha256(content).hexdigest() != sources[scene]["sha256"]:
            raise ValueError(f"Background checksum mismatch: {scene}")
        with Image.open(io.BytesIO(content)) as raw:
            base = ImageOps.exif_transpose(raw).convert("RGB")
        base.thumbnail((SIZE, SIZE), Image.Resampling.LANCZOS)
        width, height = base.size
        for position, x in (("on", pair["on_x"]), ("beside", pair["beside_x"])):
            y = pair["y"]
            image, box = place_cone(base, x*width, y*height, pair["height"]*height)
            sample = f'{pair["id"]}_{position}'
            raw_path = f"images/{sample}_full.png"
            box_path = f"images/{sample}_boxed.png"
            image.save(ROOT / raw_path)
            left, top, right, bottom = box
            ImageDraw.Draw(image).rectangle((left-3,top-3,right+3,bottom+3),
                                            outline=(0, 225, 255), width=3)
            image.save(ROOT / box_path)
            records.append(dict(sample_id=sample,pair_id=pair["id"],scene_id=scene,
                                source_member=sources[scene]["member"],target="traffic cone",
                                position=position,gold="YES" if position=="on" else "NO",
                                anchor_x=round(x*width),anchor_y=round(y*height),
                                box_xyxy=json.dumps(box),full=raw_path,boxed=box_path))
    with (ROOT / "manifest.csv").open("w",encoding="utf-8",newline="") as file:
        writer = csv.DictWriter(file,fieldnames=list(records[0]))
        writer.writeheader()
        writer.writerows(records)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--archive", type=Path)
    args = parser.parse_args()
    if args.archive:
        extract(args.archive)
    prepare()

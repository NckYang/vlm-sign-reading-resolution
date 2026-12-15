"""Create fixed-dimension resolution variants of the three approved pairs."""
import csv

from PIL import Image, ImageDraw

from build_previews import PAIRS, ROOT, cutout

target = ROOT / "quality-pilot"
target.mkdir(exist_ok=True)
photo = cutout()
rows = []
for i, spec in enumerate(PAIRS, 1):
    left, right = spec["edges"]
    for pos in ("on", "beside"):
        stem = f"pair-{i:02}-{pos}"
        with Image.open(ROOT / f"{stem}.jpg") as source:
            img = source.convert("RGB")
        width, height = img.size
        outputs = {}
        for name, divisor in (("full", 1), ("half", 2), ("quarter", 4), ("boxed", 1)):
            frame = img.copy()
            if divisor > 1:
                frame = frame.resize((width//divisor, height//divisor), Image.Resampling.LANCZOS)
                frame = frame.resize((width, height), Image.Resampling.BICUBIC)
            if name == "boxed":
                box_width = round((right-left)*width*spec["fraction"])
                box_height = round(box_width*photo.height/photo.width)
                x = round(((left+right)/2 if pos=="on" else spec["beside"])*width)
                y = round(spec["y"]*height)
                start = x-box_width//2
                ImageDraw.Draw(frame).rectangle(
                    (start-3, y-box_height-3, start+box_width+3, y+3),
                    outline=(0,225,255), width=3,
                )
            path = target / f"{stem}-{name}.png"
            frame.save(path)
            outputs[name] = path.name
        rows.append(dict(sample_id=stem, pair_id=f"p{i:02}", scene_id=spec["scene"],
                         gold="YES" if pos=="on" else "NO", **outputs))
with (target/"manifest.csv").open("w", newline="", encoding="utf-8") as file:
    writer = csv.DictWriter(file, fieldnames=list(rows[0]))
    writer.writeheader()
    writer.writerows(rows)

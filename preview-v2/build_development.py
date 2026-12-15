"""Create original-resolution development pairs from four distinct photos."""
import csv
import hashlib
import json
from pathlib import Path

from PIL import Image, ImageEnhance, ImageOps

from build_previews import ROOT, at_contact, cutout, pair_panel

PLACEMENTS = (
    ("c01", .81, (.020, .150), .27, .68),
    ("c02", .80, (.405, .810), .18, .51),
    ("c08", .75, (.326, .604), .79, .70),
    ("c10", .74, (.382, .703), .17, .64),
)
DIRECTORY = ROOT / "development"
BACKGROUNDS = DIRECTORY / "backgrounds"


def main():
    original_cone = cutout()
    provenance = json.loads((BACKGROUNDS / "members.json").read_text())
    rows = []
    presence_rows = []
    for number, (key, y_fraction, edges, beside, fraction) in enumerate(PLACEMENTS, 1):
        path = BACKGROUNDS / f"{key}.jpg"
        image = ImageOps.exif_transpose(Image.open(path)).convert("RGB")
        image.thumbnail((1000, 1000), Image.Resampling.LANCZOS)
        left, right = edges
        width = round(image.width * (right-left) * fraction)
        height = round(width * original_cone.height / original_cone.width)
        cone = original_cone.resize((width, height), Image.Resampling.LANCZOS)
        cone = ImageEnhance.Brightness(ImageEnhance.Color(cone).enhance(.85)).enhance(.94)
        pair_id = f"d{number:02}"
        y = round(y_fraction * image.height)
        frames = []
        for position, x in (("on", (left+right)/2), ("beside", beside)):
            sample_id = f"{pair_id}-{position}"
            filename = f"{sample_id}.png"
            frame = at_contact(image, cone, round(x*image.width), y)
            frame.save(DIRECTORY / filename)
            frames.append(frame)
            rows.append(dict(sample_id=sample_id, pair_id=pair_id, scene_id=key,
                             gold="YES" if position=="on" else "NO", full=filename,
                             source_member=provenance[key],
                             source_sha256=hashlib.sha256(path.read_bytes()).hexdigest()))
        pair_panel(number, frames).save(DIRECTORY / f"{pair_id}-preview.jpg", quality=94)
        image.save(DIRECTORY / f"{pair_id}-empty.png")
        presence_rows.extend((
            dict(sample_id=f"{pair_id}-on", pair_id=pair_id, scene_id=key,
                 gold="YES", full=f"{pair_id}-on.png"),
            dict(sample_id=f"{pair_id}-empty", pair_id=pair_id, scene_id=key,
                 gold="NO", full=f"{pair_id}-empty.png"),
        ))
    for name, records in (("manifest.csv", rows), ("cone-presence.csv", presence_rows)):
        with (DIRECTORY / name).open("w", newline="", encoding="utf-8") as file:
            writer = csv.DictWriter(file, fieldnames=list(records[0]))
            writer.writeheader()
            writer.writerows(records)


if __name__ == "__main__":
    main()

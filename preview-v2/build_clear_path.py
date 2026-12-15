"""Create on-path versus clear-path resolution variants."""
import csv

from PIL import Image, ImageEnhance, ImageOps

from build_previews import BACKGROUNDS, PAIRS, ROOT, at_contact, cutout

source = ROOT / "development"
output = ROOT / "clear-path"
output.mkdir(exist_ok=True)
with (source / "cone-presence.csv").open(encoding="utf-8", newline="") as file:
    manifest = list(csv.DictReader(file))

def resolution_variants(sample, original):
    width, height = original.size
    for condition, divisor in (("full", 1), ("half", 2), ("quarter", 4)):
        frame = original
        if divisor > 1:
            frame = original.resize((width // divisor, height // divisor), Image.Resampling.LANCZOS)
            frame = frame.resize((width, height), Image.Resampling.BICUBIC)
        name = f'{sample["sample_id"]}-{condition}.png'
        frame.save(output / name)
        sample[condition] = name
    return sample


# The yellow strip in d01 touches a street pole. Use a reviewed clear path
# instead of treating that image as the negative control.
rows = []
for sample in manifest:
    if sample["pair_id"] == "d01":
        continue
    with Image.open(source / sample.pop("full")) as raw:
        rows.append(resolution_variants(sample, raw.convert("RGB")))

spec = PAIRS[1]
with Image.open(BACKGROUNDS / f'{spec["scene"]}.jpg') as raw:
    clear = ImageOps.exif_transpose(raw).convert("RGB")
clear.thumbnail((1000, 1000), Image.Resampling.LANCZOS)
left, right = spec["edges"]
sprite = cutout()
width = round((right-left)*clear.width*spec["fraction"])
sprite = sprite.resize((width, round(width*sprite.height/sprite.width)), Image.Resampling.LANCZOS)
sprite = ImageEnhance.Brightness(ImageEnhance.Color(sprite).enhance(.85)).enhance(.94)
obstructed = at_contact(clear, sprite, round((left+right)/2*clear.width), round(spec["y"]*clear.height))
for position, gold, frame in (("on", "YES", obstructed), ("empty", "NO", clear)):
    sample = dict(sample_id=f"d05-{position}", pair_id="d05", scene_id=spec["scene"], gold=gold)
    rows.append(resolution_variants(sample, frame))
with (output / "manifest.csv").open("w", encoding="utf-8", newline="") as file:
    writer = csv.DictWriter(file, fieldnames=list(rows[0]))
    writer.writeheader()
    writer.writerows(rows)

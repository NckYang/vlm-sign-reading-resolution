"""Build paired arrow questions from manually annotated photographs."""
import argparse
import csv
from pathlib import Path

from PIL import Image, ImageOps

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parent,
                    help="Directory containing annotations.csv and sources/")
ROOT = parser.parse_args().root
images = ROOT/"images"
images.mkdir(exist_ok=True)
rows = []
with (ROOT/"annotations.csv").open(encoding="utf-8", newline="") as file:
    signs = list(csv.DictReader(file))
for sign in signs:
    key = sign["sign_id"]
    with Image.open(ROOT/"sources"/sign["file"]) as source:
        source = ImageOps.exif_transpose(source).convert("RGB")
    x0,y0,x1,y1 = (float(v) for v in sign["crop"].split())
    image = source.crop((round(x0*source.width), round(y0*source.height),
                         round(x1*source.width), round(y1*source.height)))
    image.thumbnail((1000,1000), Image.Resampling.LANCZOS)
    width,height = image.size
    levels = {}
    for level, divisor in (("full",1),("half",2),("quarter",4)):
        frame = image
        if divisor > 1:
            frame = frame.resize((width//divisor,height//divisor),Image.Resampling.LANCZOS)
            frame = frame.resize((width,height),Image.Resampling.BICUBIC)
        levels[level] = f"images/{key}-{level}.png"
        frame.save(ROOT/levels[level])
    for arrow in ("top","bottom"):
        facility = sign[arrow+"_facility"]
        row_name = sign[arrow+"_row"] or arrow
        prompts = {
            "row": f"Does the arrow in the {row_name} row of this sign point left or right?",
            "facility": f"Does the arrow for {facility} on this sign point left or right?",
        }
        for task,prompt in prompts.items():
            rows.append(dict(sample_id=f"{key}-{arrow}-{task}",sign_id=key, task=task,arrow=arrow,
                             facility=facility,gold=sign[arrow+"_gold"],
                             prompt=prompt+" Answer with exactly LEFT or RIGHT.",**levels))
with (ROOT/"manifest.csv").open("w",encoding="utf-8",newline="") as file:
    writer = csv.DictWriter(file,fieldnames=list(rows[0]))
    writer.writeheader()
    writer.writerows(rows)

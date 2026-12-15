"""Render the frozen formal sample and its three resolution levels."""
import argparse
import csv
import hashlib
import json
import shutil
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageEnhance, ImageOps

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT.parent/"preview-v2"))
from build_previews import at_contact, cutout

SCALES = (("full", 1), ("half", 2), ("quarter", 4))


def load_backgrounds(selection, candidates):
    members = json.loads((candidates/"members.json").read_text())
    output = ROOT/"backgrounds"
    output.mkdir(exist_ok=True)
    provenance = {}
    for row in selection:
        key = row["candidate"]
        path = output/f"{key}.jpg"
        shutil.copyfile(candidates/f"{key}.jpg", path)
        provenance[key] = dict(archive_member=members[key],
                               sha256=hashlib.sha256(path.read_bytes()).hexdigest())
    (ROOT/"sources.json").write_text(json.dumps(provenance, indent=2)+"\n", encoding="utf-8")
    return provenance


def write_gallery(panels):
    for start in range(0,len(panels),20):
        group=panels[start:start+20]
        sheet = Image.new("RGB", (1350, 180*((len(group)+4)//5)), "white")
        draw = ImageDraw.Draw(sheet)
        for i,(key, image) in enumerate(group):
            x,y = i%5*270,i//5*180
            sheet.paste(image,(x,y))
            draw.text((x+6,y+157),key,fill="black")
        sheet.save(ROOT/f"review-{start//20+1}.jpg", quality=92)


def render(selection, provenance):
    images = ROOT/"images"
    images.mkdir(exist_ok=True)
    original_sprite = cutout()
    rows, panels = [], []
    for placement in selection:
        key = placement["candidate"]
        pair = placement["pair_id"]
        path = ROOT/"backgrounds"/f"{key}.jpg"
        digest = hashlib.sha256(path.read_bytes()).hexdigest()
        if digest != provenance[key]["sha256"]:
            raise ValueError(f"Unexpected background content: {key}")
        with Image.open(path) as raw:
            clear = ImageOps.exif_transpose(raw).convert("RGB")
        clear.thumbnail((1000,1000), Image.Resampling.LANCZOS)
        width,height = clear.size
        left,right,y,ratio = (float(placement[name]) for name in ("left","right","y","ratio"))
        sprite_width = round((right-left)*width*ratio)
        sprite_height = round(sprite_width * original_sprite.height / original_sprite.width)
        x,y = round((left+right)/2*width), round(y*height)
        if sprite_width < 15 or y <= sprite_height or x-sprite_width/2 < 0:
            raise ValueError(f"Unreasonable placement: {pair}")
        sprite = original_sprite.resize((sprite_width,sprite_height),Image.Resampling.LANCZOS)
        sprite = ImageEnhance.Brightness(ImageEnhance.Color(sprite).enhance(.85)).enhance(.94)
        occupied = at_contact(clear,sprite,x,y)
        panels.append((pair+" "+key,ImageOps.contain(occupied,(265,150))))
        for position,gold,frame in (("on","YES",occupied),("empty","NO",clear)):
            sample = f"{pair}-{position}"
            row = dict(sample_id=sample,pair_id=pair,scene_id=key,gold=gold,
                       background_sha256=digest,source_member=provenance[key]["archive_member"])
            for condition,divisor in SCALES:
                variant = frame
                if divisor > 1:
                    variant = frame.resize((width//divisor,height//divisor),Image.Resampling.LANCZOS)
                    variant = variant.resize((width,height),Image.Resampling.BICUBIC)
                filename = f"images/{sample}-{condition}.png"
                variant.save(ROOT/filename)
                row[condition] = filename
            rows.append(row)
    with (ROOT/"manifest.csv").open("w",newline="",encoding="utf-8") as file:
        writer=csv.DictWriter(file,fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    write_gallery(panels)
    print(f"Rendered {len(rows)//2} pairs, {len(rows)*len(SCALES)} distinct inputs.")


if __name__ == "__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--candidates",type=Path)
    args=parser.parse_args()
    with (ROOT/"placements.csv").open(encoding="utf-8",newline="") as file:
        selection=list(csv.DictReader(file))
    if len({r["candidate"] for r in selection}) != len(selection):
        raise ValueError("Backgrounds must be unique")
    provenance = (load_backgrounds(selection,args.candidates) if args.candidates else
                  json.loads((ROOT/"sources.json").read_text()))
    render(selection,provenance)

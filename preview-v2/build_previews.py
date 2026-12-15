"""Make position-controlled previews from existing photos without changing the pilot."""
from pathlib import Path

from PIL import Image, ImageChops, ImageDraw, ImageEnhance, ImageFilter, ImageFont, ImageOps

ROOT = Path(__file__).resolve().parent
BACKGROUNDS = ROOT.parent / "pilot" / "backgrounds"
SOURCE = ROOT / "cone-kmj.jpg"

# Each pair records measured left/right paving edges at the contact row.
# Coordinates are fractions of the same unwarped background image.
PAIRS = (
    {"scene": "scene01", "y": .744, "edges": (.453, .711), "beside": .854, "fraction": .74},
    {"scene": "scene03", "y": .742, "edges": (.414, .620), "beside": .276, "fraction": .81},
    {"scene": "scene05", "y": .808, "edges": (.418, .470), "beside": .634, "fraction": .94},
)


def cutout():
    photo = ImageOps.exif_transpose(Image.open(SOURCE)).convert("RGB")
    red, green, blue = photo.split()
    lightness_floor = ImageChops.darker(red, ImageChops.darker(green, blue))
    white = ImageOps.expand(lightness_floor.point(lambda v: 255 if v >= 232 else 0), 2, fill=255)
    ImageDraw.floodfill(white, (0, 0), 128)
    alpha = white.crop((2, 2, photo.width + 2, photo.height + 2))
    alpha = alpha.point(lambda v: 0 if v == 128 else 255).filter(ImageFilter.GaussianBlur(.65))
    photo.putalpha(alpha)
    return photo.crop(alpha.getbbox())


def at_contact(background, sprite, x, y):
    # The bottom of the photographed base anchors the sprite. Keep the same
    # sprite and soft contact shadow in both positions.
    frame = background.copy()
    shade = Image.new("L", frame.size)
    width = sprite.width
    left, top = x - width // 2, y - sprite.height
    ImageDraw.Draw(shade).ellipse(
        (left + width*.04, y-width*.12, left+width*.99, y+width*.035),
        fill=64,
    )
    shade = shade.filter(ImageFilter.GaussianBlur(max(1, width*.044)))
    frame.paste((25, 24, 24), (0, 0, frame.width, frame.height), shade)
    frame.paste(sprite, (left, top), sprite)
    return frame


def pair_panel(number, frames):
    width, gap, header = 460, 14, 37
    scaled = [ImageOps.contain(f, (width, 490)) for f in frames]
    panel = Image.new("RGB", (width*2+gap, scaled[0].height+header), "#f4f4f2")
    draw = ImageDraw.Draw(panel)
    font = ImageFont.truetype("arial.ttf", 16)
    for col, (image, label) in enumerate(zip(scaled, ("Cone on path", "Cone beside path"))):
        x = col*(width+gap)
        draw.text((x+10, 8), f"{number:02d}   {label}", font=font, fill="#151515")
        panel.paste(image, (x+(width-image.width)//2, header))
    return panel


def main():
    source = cutout()
    panels = []
    for number, pair in enumerate(PAIRS, 1):
        with Image.open(BACKGROUNDS/f'{pair["scene"]}.jpg') as raw:
            background = ImageOps.exif_transpose(raw).convert("RGB")
        background.thumbnail((1000, 1000), Image.Resampling.LANCZOS)
        left, right = pair["edges"]
        base_width = round((right-left) * background.width * pair["fraction"])
        sprite = source.resize((base_width, round(base_width*source.height/source.width)),
                               Image.Resampling.LANCZOS)
        sprite = ImageEnhance.Color(sprite).enhance(.85)
        sprite = ImageEnhance.Brightness(sprite).enhance(.94)
        y = round(pair["y"] * background.height)
        on, beside = (round(x*background.width) for x in ((left+right)/2, pair["beside"]))
        assert abs(beside - (left+right)/2*background.width) > (
            (right-left)*background.width/2 + base_width/2 + 8)
        frames = [at_contact(background, sprite, x, y) for x in (on, beside)]
        for frame, label in zip(frames, ("on", "beside")):
            frame.save(ROOT/f"pair-{number:02d}-{label}.jpg", quality=95)
        panel = pair_panel(number, frames)
        panel.save(ROOT/f"pair-{number:02d}.jpg", quality=94)
        panels.append(panel)
        print(pair["scene"], "base px", base_width, "height px", sprite.height, "anchors", on, beside, y)
    sheet = Image.new("RGB", (panels[0].width, sum(p.height for p in panels)+24), "#dedede")
    y = 0
    for panel in panels:
        sheet.paste(panel, (0, y))
        y += panel.height+12
    sheet.save(ROOT/"paired-preview.jpg", quality=94)


if __name__ == "__main__":
    main()

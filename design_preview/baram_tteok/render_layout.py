"""Render an asset-only layout proof at the game's logical resolution."""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).parent
SIZE = (1467, 960)
canvas = Image.open(ROOT / "background_candidate.png").convert("RGBA").resize(SIZE, Image.Resampling.LANCZOS)


def place(name, center, width, height=None):
    image = Image.open(ROOT / f"{name}_candidate.png").convert("RGBA")
    alpha = image.getchannel("A")
    image = image.crop(alpha.point(lambda value: 255 if value > 40 else 0).getbbox())
    if height is None:
        height = round(width * image.height / image.width)
    else:
        width = round(min(width / image.width, height / image.height) * image.width)
        height = round(width * image.height / image.width)
    image = image.resize((width, height), Image.Resampling.LANCZOS)
    x, y = center
    canvas.alpha_composite(image, (round(x - width / 2), round(y - height / 2)))


place("banner", (734, 112), 790)
place("gauge", (734, 454), 900)
# The target texture is extracted from the concept; the game will move and resize it.
arc = ImageDraw.Draw(canvas)
cx, cy = 734, 625
arc.arc((cx - 344, cy - 344, cx + 344, cy + 344), 205, 335,
        fill=(166, 108, 37, 220), width=3)
place("target", (734, 296), 100)
place("needle", (734, 454), 400, 320)
place("pivot", (734, 625), 76)
for x in (554, 644, 734, 824, 914):
    place("result", (x, 714), 72)
for x, color in ((554, (49, 213, 94, 153)), (644, (216, 68, 59, 153))):
    result_color = Image.new("RGBA", SIZE)
    ImageDraw.Draw(result_color).ellipse((x - 25, 689, x + 25, 739), fill=color)
    canvas.alpha_composite(result_color)
place("button", (734, 830), 620)

draw = ImageDraw.Draw(canvas)
button_font = ImageFont.truetype("C:/Windows/Fonts/georgiab.ttf", 54)
# Use the lettering from the approved concept itself to keep its brushwork and size.
reference = Image.open(ROOT / "reference_concept.png").convert("RGB")
letters = reference.crop((530, 50, 1065, 185)).convert("RGBA")
pixels = letters.load()
for yy in range(letters.height):
    for xx in range(letters.width):
        r, g, b, _ = pixels[xx, yy]
        darkness = max(0, min(255, int((108 - max(r, g, b)) * 4)))
        if yy < 12:
            darkness = 0
        pixels[xx, yy] = (24, 42, 23, darkness)
letters = letters.crop(letters.getchannel("A").getbbox())
letters = letters.resize((round(letters.width * .925), round(letters.height * .925)), Image.Resampling.LANCZOS)
canvas.alpha_composite(letters, (734 - letters.width // 2, 113 - letters.height // 2))
draw.text((734, 830), "SPACE", font=button_font, fill=(255, 242, 204), anchor="mm")
canvas.convert("RGB").save(ROOT / "layout_preview.png", quality=95)

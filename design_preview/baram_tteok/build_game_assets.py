"""Export approved layered concept art at the game's 1467x960 resolution."""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import math

ROOT = Path(__file__).parent
OUT = ROOT.parents[1] / "4주차/assets/topview/ui"
OUT.mkdir(parents=True, exist_ok=True)


def trimmed(name):
    image = Image.open(ROOT / f"{name}_candidate.png").convert("RGBA")
    bbox = image.getchannel("A").point(lambda a: 255 if a > 40 else 0).getbbox()
    return image.crop(bbox)


def sized(name, width):
    image = trimmed(name)
    height = round(width * image.height / image.width)
    image.resize((width, height), Image.Resampling.LANCZOS).save(OUT / f"preparation_v2_{name}.png")
    return width, height


Image.open(ROOT / "background_candidate.png").convert("RGB").resize(
    (1467, 960), Image.Resampling.LANCZOS).save(OUT / "preparation_v2_background.png")
for name, width in (("banner", 790), ("gauge", 900), ("needle", 20),
                    ("pivot", 76), ("result", 72), ("button", 620)):
    print(name, sized(name, width))

# Thin inner brass arc, separate from the rice-cake art and smoothly antialiased.
arc_scale = 3
arc = Image.new("RGBA", (1467 * arc_scale, 960 * arc_scale))
ImageDraw.Draw(arc).arc((390 * arc_scale, 281 * arc_scale,
                         1078 * arc_scale, 969 * arc_scale), 205, 335,
                        fill=(166, 108, 37, 220), width=3 * arc_scale)
arc.resize((1467, 960), Image.Resampling.LANCZOS).save(OUT / "preparation_v2_arc.png")

for name, tint in (("success", (49, 213, 94, 153)),
                   ("failure", (216, 68, 59, 153))):
    medal = Image.open(OUT / "preparation_v2_result.png").convert("RGBA")
    glow = Image.new("RGBA", medal.size)
    ImageDraw.Draw(glow).ellipse((10, 10, 62, 62), fill=tint)
    medal.alpha_composite(glow)
    medal.save(OUT / f"preparation_v2_result_{name}.png")

# Separate exact concept lettering, centered by its alpha bounds at runtime.
reference = Image.open(ROOT / "reference_concept.png").convert("RGB")
letters = reference.crop((530, 50, 1065, 185)).convert("RGBA")
pixels = letters.load()
for y in range(letters.height):
    for x in range(letters.width):
        r, g, b, _ = pixels[x, y]
        alpha = max(0, min(255, (108 - max(r, g, b)) * 4)) if y >= 12 else 0
        pixels[x, y] = (24, 42, 23, alpha)
letters = letters.crop(letters.getchannel("A").getbbox())
letters.resize((round(letters.width * .925), round(letters.height * .925)),
               Image.Resampling.LANCZOS).save(OUT / "preparation_v2_title.png")

font = ImageFont.truetype("C:/Windows/Fonts/georgiab.ttf", 54)
text_box = font.getbbox("SPACE")
space = Image.new("RGBA", (text_box[2] - text_box[0] + 8, text_box[3] - text_box[1] + 8))
ImageDraw.Draw(space).text((4 - text_box[0], 4 - text_box[1]), "SPACE", font=font,
                           fill=(255, 242, 204, 255))
space.save(OUT / "preparation_v2_space.png")

# Draw the target inside the curved gauge. Its angular width matches the hit test.
texture = Image.open(ROOT / "reference_target_crop.png").convert("RGB").crop((45, 35, 85, 95))
for attempt in range(5):
    zone_width = .24 - .03 * attempt
    half_angle = math.radians(180 * zone_width / 2)
    scale = 4
    local_left, local_top = 534, 234
    local_size = (400, 155)
    mask_large = Image.new("L", (local_size[0] * scale, local_size[1] * scale))
    points = []
    for radius, angles in ((378, range(101)), (270, range(100, -1, -1))):
        for step in angles:
            angle = -half_angle + 2 * half_angle * step / 100
            x = 734 + radius * math.sin(angle) - local_left
            y = 625 - radius * math.cos(angle) - local_top
            points.append((round(x * scale), round(y * scale)))
    ImageDraw.Draw(mask_large).polygon(points, fill=255)
    mask = mask_large.resize(local_size, Image.Resampling.LANCZOS)
    mask = mask.filter(ImageFilter.GaussianBlur(.7))
    mask = mask.point(lambda alpha: round(alpha * .50))
    stamp = texture.resize(local_size, Image.Resampling.LANCZOS).convert("RGBA")
    stamp.putalpha(mask)
    base = Image.new("RGBA", (1467, 960))
    base.alpha_composite(stamp, (local_left, local_top))
    base.save(OUT / f"preparation_v2_target_{attempt}.png")

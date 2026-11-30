"""Build the reusable, text-free result screen art."""
from pathlib import Path
from math import cos, sin, tau
import random

from PIL import Image, ImageDraw, ImageFilter


OUT = Path(__file__).resolve().parent / 'assets' / 'topview' / 'ui'
OUT.mkdir(parents=True, exist_ok=True)


def wood(draw, rect, seed):
    rng = random.Random(seed)
    x0, y0, x1, y1 = rect
    draw.rounded_rectangle(rect, radius=8, fill=(113, 55, 15, 255))
    draw.rounded_rectangle((x0 + 2, y0 + 2, x1 - 2, y1 - 2), radius=7,
                           fill=(239, 151, 49, 255))
    draw.rounded_rectangle((x0 + 5, y0 + 5, x1 - 5, y1 - 5), radius=5,
                           fill=(183, 91, 24, 255))
    for _ in range(90):
        y = rng.randrange(y0 + 8, y1 - 7)
        x = rng.randrange(x0 + 9, x1 - 20)
        length = rng.randrange(12, min(100, x1 - x))
        draw.line((x, y, x + length, y), fill=(120, 60, 21, 55), width=1)


panel = Image.new('RGBA', (640, 500), (0, 0, 0, 0))
d = ImageDraw.Draw(panel, 'RGBA')
d.rounded_rectangle((11, 13, 634, 495), radius=7, fill=(73, 37, 14, 65))
wood(d, (5, 5, 629, 489), 4)
d.rectangle((17, 17, 617, 477), fill=(113, 61, 24, 255))
d.rectangle((20, 20, 614, 474), fill=(255, 241, 207, 255))
for y in range(21, 474):
    shade = round(4 * abs(y - 247) / 227)
    d.line((21, y, 613, y), fill=(255 - shade, 244 - shade, 215 - shade, 255))
d.rectangle((20, 20, 614, 474), outline=(186, 111, 42, 255), width=2)
panel.save(OUT / 'result_panel.png')

button = Image.new('RGBA', (430, 84), (0, 0, 0, 0))
d = ImageDraw.Draw(button, 'RGBA')
d.rounded_rectangle((5, 8, 425, 82), radius=15, fill=(63, 32, 13, 90))
wood(d, (3, 3, 424, 76), 9)
d.rounded_rectangle((12, 11, 415, 65), radius=9, fill=(185, 94, 24, 255))
d.line((22, 16, 405, 16), fill=(255, 191, 83, 200), width=2)
button.save(OUT / 'result_button.png')

medal = Image.new('RGBA', (190, 190), (0, 0, 0, 0))
d = ImageDraw.Draw(medal, 'RGBA')
cx = cy = 95
for i in range(20):
    angle = tau * i / 20
    x, y = cx + 72 * cos(angle), cy + 72 * sin(angle)
    d.ellipse((x - 18, y - 18, x + 18, y + 18), fill=(125, 63, 19, 255))
    d.ellipse((x - 15, y - 16, x + 15, y + 14), fill=(231, 139, 37, 255))
d.ellipse((18, 18, 172, 172), fill=(107, 51, 14, 255))
d.ellipse((23, 23, 167, 167), fill=(241, 157, 50, 255))
d.ellipse((29, 29, 161, 161), fill=(123, 64, 22, 255))
d.ellipse((34, 34, 156, 156), fill=(178, 93, 30, 255))
d.ellipse((42, 42, 148, 148), outline=(249, 188, 79, 255), width=3)
medal.save(OUT / 'result_medal.png')

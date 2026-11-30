"""Build the text-free, symmetrical four-bay shelf and matching nameplate."""
from pathlib import Path
import random
import sys

from PIL import Image, ImageDraw


ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / '2주차'))
from shelf_layout import SHELF_RECT, divider_centers, product_slots  # noqa: E402

OUT = Path(__file__).resolve().parent / 'assets' / 'topview' / 'ui'
OUT.mkdir(parents=True, exist_ok=True)
W, H = SHELF_RECT[2:]
W, H = int(W), int(H)


def strokes(draw, rect, count, seed, color):
    rng = random.Random(seed)
    x0, y0, x1, y1 = rect
    for _ in range(count):
        x = rng.randrange(x0, x1 - 12)
        y = rng.randrange(y0, y1)
        length = min(x1 - x, rng.randrange(8, 95))
        draw.line((x, y, x + length, y), fill=color, width=1)


shelf = Image.new('RGBA', (W, H), (0, 0, 0, 0))
d = ImageDraw.Draw(shelf, 'RGBA')

# A quiet cream surround follows the existing game's wood and parchment palette.
d.rounded_rectangle((15, 5, W - 16, H - 5), radius=44, fill=(126, 75, 30, 100))
d.rounded_rectangle((19, 3, W - 20, H - 9), radius=42,
                    fill=(255, 237, 199, 255), outline=(145, 84, 36, 255), width=4)
d.rounded_rectangle((29, 13, W - 30, H - 19), radius=34,
                    outline=(255, 251, 226, 255), width=4)

# The backboard is continuous; its three dividers use the exact midpoints
# between the same four centers used for products, labels, and mouse clicks.
d.rounded_rectangle((43, 65, W - 44, 351), radius=16,
                    fill=(121, 67, 29, 255))
d.rectangle((49, 72, W - 50, 340), fill=(249, 225, 182, 255))
for y in range(73, 340):
    shade = round(22 * (y - 73) / 267)
    d.line((50, y, W - 51, y), fill=(255 - shade, 239 - shade, 203 - shade, 255))
strokes(d, (54, 82, W - 54, 322), 280, 20, (168, 110, 58, 27))

divider_x = [round(x - SHELF_RECT[0]) for x in divider_centers()]
for x in divider_x:
    d.rectangle((x - 8, 69, x + 8, 331), fill=(105, 54, 20, 110))
    d.rectangle((x - 6, 68, x + 6, 327), fill=(176, 94, 32, 255))
    d.rectangle((x - 3, 70, x + 2, 325), fill=(244, 159, 64, 255))
    d.line((x - 2, 72, x - 2, 322), fill=(255, 214, 121, 190), width=2)

# Top rail, shelf floor and lower fascia share the same straight wood grain.
d.rounded_rectangle((32, 34, W - 33, 78), radius=17,
                    fill=(116, 59, 20, 255))
d.rounded_rectangle((36, 36, W - 37, 70), radius=14,
                    fill=(213, 120, 41, 255))
d.line((54, 42, W - 55, 42), fill=(255, 205, 104, 230), width=4)
strokes(d, (55, 47, W - 55, 66), 70, 33, (118, 62, 26, 62))

d.rectangle((43, 325, W - 44, 365), fill=(141, 70, 25, 255))
d.rectangle((48, 325, W - 49, 347), fill=(234, 147, 55, 255))
d.line((50, 328, W - 51, 328), fill=(255, 207, 112, 240), width=3)
strokes(d, (52, 334, W - 52, 359), 95, 51, (124, 62, 23, 60))
d.rounded_rectangle((33, 358, W - 34, H - 21), radius=15,
                    fill=(146, 75, 28, 255))
d.rounded_rectangle((39, 364, W - 40, H - 28), radius=12,
                    fill=(225, 137, 51, 255))
strokes(d, (48, 370, W - 48, H - 35), 120, 78, (114, 57, 22, 50))
d.line((50, 368, W - 51, 368), fill=(255, 195, 92, 220), width=3)
shelf.save(OUT / 'shelf_wood.png')

# Draw once and reuse it for each slot, so every label has identical padding.
plate_w = round(product_slots()[0][2])
plate = Image.new('RGBA', (plate_w, 72), (0, 0, 0, 0))
d = ImageDraw.Draw(plate, 'RGBA')
d.rounded_rectangle((2, 4, plate_w - 2, 70), radius=13,
                    fill=(91, 51, 24, 75))
d.rounded_rectangle((2, 1, plate_w - 3, 66), radius=12,
                    fill=(255, 249, 226, 255), outline=(137, 87, 43, 255), width=3)
d.rounded_rectangle((6, 5, plate_w - 7, 61), radius=9,
                    outline=(239, 203, 143, 255), width=2)
plate.save(OUT / 'shelf_nameplate.png')

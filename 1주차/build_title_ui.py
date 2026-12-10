"""Build crisp, text-correct title and button layers for the opening scene."""
from pathlib import Path
import os
from PIL import Image, ImageDraw, ImageFont


ROOT = Path(__file__).resolve().parent.parent
OUT = Path(__file__).resolve().parent / 'start assets'
FONT = ROOT / 'assets' / 'fonts' / 'Jua-Regular.ttf'
OUT.mkdir(exist_ok=True)


def centered(draw, xy, value, font, fill, stroke_width=0, stroke_fill=None):
    draw.text(xy, value, font=font, anchor='mm', fill=fill,
              stroke_width=stroke_width, stroke_fill=stroke_fill)


def rounded_title(draw, xy, value, font, weight=3):
    color = (68, 34, 18, 255)
    centered(draw, xy, value, font, color, 8, (255, 232, 186, 255))
    if weight:
        centered(draw, xy, value, font, color, weight, color)


title = Image.new('RGBA', (980, 300), (0, 0, 0, 0))
d = ImageDraw.Draw(title)
hanja = ImageFont.truetype(str(Path(os.environ.get('WINDIR', 'C:/Windows')) / 'Fonts' / 'malgunbd.ttf'), 160)
rounded = ImageFont.truetype(str(FONT), 177)
subtitle = ImageFont.truetype(str(FONT), 55)
hanja_width = d.textlength('魑', font=hanja)
hangul_width = d.textlength('마트', font=rounded)
gap = 4
left = 490 - (hanja_width + gap + hangul_width) / 2
rounded_title(d, (left + hanja_width / 2, 111), '魑', hanja, weight=0)
rounded_title(d, (left + hanja_width + gap + hangul_width / 2, 111), '마트', rounded)
centered(d, (490, 243), '도깨비의 장보기 소동', subtitle,
         (80, 43, 23, 255), 3, (255, 236, 199, 255))
# Downsample with Lanczos once so SDL can draw the logo at its native size.
title = title.resize((520, 160), Image.Resampling.LANCZOS)
title.save(OUT / 'start-title.png', optimize=True)

button = Image.new('RGBA', (760, 230), (0, 0, 0, 0))
d = ImageDraw.Draw(button)
d.rounded_rectangle((13, 17, 749, 217), radius=78,
                    fill=(77, 40, 17, 95))
d.rounded_rectangle((8, 8, 752, 208), radius=76,
                    fill=(113, 59, 24, 255), outline=(91, 46, 20, 255), width=7)
d.rounded_rectangle((19, 19, 741, 194), radius=66,
                    fill=(246, 190, 101, 255), outline=(255, 216, 138, 255), width=6)
d.rounded_rectangle((32, 30, 728, 180), radius=57,
                    fill=(255, 245, 218, 255), outline=(167, 105, 44, 255), width=4)
centered(d, (380, 105), '게임 시작', ImageFont.truetype(str(FONT), 95),
         (74, 38, 18, 255))
button.save(OUT / 'start-button-wood.png', optimize=True)

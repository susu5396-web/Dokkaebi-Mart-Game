"""Build preview-only long shelf sprites at the existing 200x1680 world size."""
from pathlib import Path
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parent
ATLAS = Image.open(ROOT / 'assets/topview/shelves_reference.png').convert('RGBA')
OUT = ROOT / 'previews/long_shelves'
OUT.mkdir(parents=True, exist_ok=True)


def build():
    for index, name in enumerate(('dairy', 'bread', 'drinks', 'ramen', 'snacks')):
        left = (30, 329, 628, 929, 1227)[index]
        products = ATLAS.crop((left, 250, left + 282, 710))
        products = products.resize((200, 520), Image.Resampling.NEAREST)
        shelf = Image.new('RGBA', (200, 1680))
        draw = ImageDraw.Draw(shelf)
        draw.rounded_rectangle((4, 5, 195, 1674), radius=18,
                               fill='#a56332', outline='#5e3a24', width=4)
        draw.rounded_rectangle((12, 12, 187, 1667), radius=10, fill='#e7a448')
        for section in range(3):
            shelf.alpha_composite(products, (0, 58 + section * 520))
            if section:
                rail = 58 + section * 520
                draw.rectangle((10, rail - 2, 189, rail + 4), fill='#b56e37')
                draw.line((12, rail, 188, rail), fill='#f7c77b', width=3)
        cap = ATLAS.crop((left, 202, left + 282, 252))
        shelf.alpha_composite(cap.resize((200, 58), Image.Resampling.NEAREST), (0, 0))
        cap = ATLAS.crop((left, 710, left + 282, 762))
        shelf.alpha_composite(cap.resize((200, 62), Image.Resampling.NEAREST), (0, 1618))
        shelf.save(OUT / f'{name}.png')


if __name__ == '__main__':
    build()

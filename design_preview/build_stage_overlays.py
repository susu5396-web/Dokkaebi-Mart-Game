"""Build selection accents on the shared stage panel without changing its layout."""
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter


OUT = Path(__file__).resolve().parents[1] / 'assets' / 'menu' / 'layers'
SIZE = (1339, 1119)
CARDS = {1: (141, 270, 683, 1002), 2: (731, 270, 1263, 1002)}


def selection(stage):
    image = Image.new('RGBA', SIZE)
    glow = Image.new('RGBA', SIZE)
    draw = ImageDraw.Draw(glow)
    box = CARDS[stage]
    for width, alpha in ((24, 36), (14, 65), (7, 110)):
        draw.rounded_rectangle(box, radius=43, outline=(255, 210, 72, alpha), width=width)
    image.alpha_composite(glow.filter(ImageFilter.GaussianBlur(12)))
    draw = ImageDraw.Draw(image)
    draw.rounded_rectangle(box, radius=43, outline=(255, 221, 102, 230), width=7)
    draw.rounded_rectangle((box[0] + 11, box[1] + 11, box[2] - 11, box[3] - 11),
                           radius=34, outline=(255, 245, 188, 165), width=3)
    image.save(OUT / f'stage_accent_{stage}.png')


def unlocked_button():
    image = Image.new('RGBA', SIZE)
    draw = ImageDraw.Draw(image)
    box = (773, 879, 1223, 961)
    draw.rounded_rectangle(box, radius=40, fill=(91, 152, 133, 255),
                           outline=(142, 79, 37, 255), width=7)
    draw.rounded_rectangle((box[0] + 7, box[1] + 7, box[2] - 7, box[3] - 7),
                           radius=34, outline=(246, 208, 105, 255), width=5)
    draw.rounded_rectangle((box[0] + 16, box[1] + 14, box[2] - 16, box[1] + 19),
                           radius=3, fill=(200, 225, 182, 95))
    image.save(OUT / 'stage_unlocked_button.png')


if __name__ == '__main__':
    selection(1)
    selection(2)
    unlocked_button()

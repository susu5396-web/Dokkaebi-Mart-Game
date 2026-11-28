"""탑뷰 UI 패널을 화면 표시 크기의 세 배 해상도로 만든다."""
from pathlib import Path
from PIL import Image, ImageDraw

OUT = Path(__file__).resolve().parent / 'assets' / 'topview' / 'ui'
OUT.mkdir(parents=True, exist_ok=True)
S = 3
PAPER, LIGHT, WOOD, DARK, GREEN = '#fff1d3', '#fff9e9', '#ad7043', '#684832', '#344d3b'


class Painter:
    def __init__(self, size):
        self.image = Image.new('RGBA', (size[0] * S, size[1] * S))
        self.draw = ImageDraw.Draw(self.image)

    def rect(self, box, fill, outline=None, width=1, radius=0):
        box = tuple(round(v * S) for v in box)
        fn = self.draw.rounded_rectangle if radius else self.draw.rectangle
        opts = dict(fill=fill, outline=outline, width=width * S)
        if radius:
            opts['radius'] = radius * S
        fn(box, **opts)

    def ellipse(self, box, fill, outline=None, width=1):
        self.draw.ellipse(tuple(round(v * S) for v in box), fill=fill,
                          outline=outline, width=width * S)

    def line(self, points, fill, width=1):
        self.draw.line([(round(x * S), round(y * S)) for x, y in points],
                       fill=fill, width=width * S, joint='curve')

    def polygon(self, points, fill):
        self.draw.polygon([(round(x * S), round(y * S)) for x, y in points], fill=fill)

    def save(self, name):
        self.image.save(OUT / f'{name}.png', optimize=True)


def raised(p, w, h, outer, inner, radius=18):
    p.rect((2, 7, w-2, h-2), DARK, radius=radius)
    p.rect((2, 2, w-2, h-8), outer, radius=radius)
    p.rect((7, 7, w-7, h-13), inner, radius=radius-4)
    p.rect((10, 10, w-10, h-16), None, outline='#e7c99a', width=2, radius=radius-7)
    for x in (13, w-19):
        p.rect((x, h-13, x+6, h-10), '#735737')


def timer():
    p = Painter((229, 81))
    raised(p, 229, 81, WOOD, PAPER, 21)
    for x in (18, 53):
        p.ellipse((x, 3, x+19, 17), '#e88772', DARK, 2)
    p.ellipse((12, 13, 79, 73), '#e79a66', DARK, 3)
    p.ellipse((20, 19, 71, 66), LIGHT, WOOD, 3)
    p.line(((45, 42), (45, 27)), DARK, 3)
    p.line(((45, 42), (56, 47)), DARK, 3)
    p.ellipse((41, 38, 49, 46), DARK)
    p.save('timer_panel')


def rice():
    p = Painter((303, 60))
    raised(p, 303, 60, '#ae875d', GREEN, 18)
    p.rect((249, 13, 287, 43), '#44614b', outline='#b9c89d', radius=6)
    p.save('rice_panel')


def minimap():
    p = Painter((396, 260))
    raised(p, 396, 260, '#a87a4a', GREEN, 19)
    p.rect((17, 17, 379, 231), '#3b5741', outline='#b5c69e', width=2, radius=11)
    for x in (18, 366):
        for y in (18, 220):
            p.rect((x, y, x+10, y+10), '#caaa73', radius=2)
    p.save('map_panel')


def shopping():
    p = Painter((356, 417))
    p.rect((5, 24, 351, 400), DARK, radius=19)
    p.rect((3, 18, 353, 391), WOOD, radius=18)
    p.rect((8, 23, 348, 386), LIGHT, radius=15)
    p.rect((13, 28, 343, 379), None, outline='#e5c499', width=2, radius=12)
    for x in range(12, 342, 14):
        p.polygon(((x, 382), (x+7, 392), (x+14, 382)), LIGHT)
    p.rect((133, 8, 224, 40), '#d88990', outline=DARK, width=2, radius=8)
    p.rect((154, 1, 203, 23), '#e9abb0', outline=DARK, width=2, radius=6)
    p.ellipse((174, 10, 182, 18), DARK)
    for x, y, flip in ((23, 367, 1), (331, 366, -1)):
        p.ellipse((x-10, y-5, x+10, y+5), '#8baa70', DARK)
        p.line(((x-12*flip, y+7), (x+12*flip, y-6)), '#53734f', 2)
    p.save('shopping_panel')


def cart():
    p = Painter((583, 86))
    raised(p, 583, 86, '#ae895f', GREEN, 20)
    p.line(((19, 27), (29, 27), (37, 55), (59, 55), (68, 35), (32, 35)), PAPER, 4)
    for x in (39, 59):
        p.ellipse((x-3, 59, x+4, 66), PAPER)
    p.save('cart_panel')


if __name__ == '__main__':
    timer()
    rice()
    minimap()
    shopping()
    cart()

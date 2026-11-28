"""탑뷰 레퍼런스의 고정 위치 UI 판을 투명 PNG로 생성한다.

글자·아이템·지도 점은 게임에서 그리므로 이 파일에는 장식과 판만 포함한다.
"""
from pathlib import Path
from PIL import Image, ImageDraw

OUT = Path(__file__).resolve().parent / 'assets' / 'topview' / 'ui'
OUT.mkdir(parents=True, exist_ok=True)

CREAM = '#fff0cf'
LIGHT = '#fff8e8'
WOOD = '#b97840'
SHADOW = '#664c36'
GREEN = '#354d39'
SAGE = '#71906d'


def canvas(size):
    return Image.new('RGBA', size, (0, 0, 0, 0))


def finish(image, name):
    # 둥근 토이 판 위에 작은 계단형 픽셀 질감을 섞는다.
    small = image.resize((image.width // 3, image.height // 3), Image.Resampling.BOX)
    dots = small.resize(image.size, Image.Resampling.NEAREST)
    mixed = Image.blend(image, dots, .42)
    mixed.putalpha(image.getchannel('A'))
    mixed.save(OUT / f'{name}.png')


def raised(draw, size, outer, inner, radius=20, inset=6):
    w, h = size
    draw.rounded_rectangle((2, 7, w - 3, h - 2), radius=radius, fill=SHADOW)
    draw.rounded_rectangle((2, 2, w - 3, h - 7), radius=radius, fill=outer)
    draw.rounded_rectangle((2 + inset, 2 + inset, w - 3 - inset, h - 7 - inset),
                           radius=max(3, radius - inset), fill=inner)


def timer():
    image = canvas((229, 81))
    d = ImageDraw.Draw(image)
    raised(d, image.size, WOOD, CREAM, 26)
    d.ellipse((10, 5, 31, 25), fill='#d96756', outline=SHADOW, width=2)
    d.ellipse((51, 5, 72, 25), fill='#d96756', outline=SHADOW, width=2)
    d.rounded_rectangle((12, 13, 69, 67), radius=17, fill='#e89863', outline=SHADOW, width=3)
    d.ellipse((19, 19, 62, 62), fill=LIGHT, outline=WOOD, width=4)
    d.line((40, 39, 40, 25), fill=SHADOW, width=3)
    d.line((40, 39, 49, 44), fill=SHADOW, width=3)
    d.rounded_rectangle((30, 8, 52, 16), radius=3, fill=WOOD)
    finish(image, 'timer_panel')


def rice():
    image = canvas((303, 60))
    d = ImageDraw.Draw(image)
    raised(d, image.size, '#b7905f', GREEN, 20, 5)
    finish(image, 'rice_panel')


def minimap():
    image = canvas((396, 260))
    d = ImageDraw.Draw(image)
    raised(d, image.size, '#9b794c', GREEN, 22, 7)
    d.rounded_rectangle((17, 18, 379, 236), radius=12, outline='#b5c5a0', width=2)
    finish(image, 'map_panel')


def shopping():
    image = canvas((356, 417))
    d = ImageDraw.Draw(image)
    # 레퍼런스의 찢긴 종이 끝과 작은 분홍 클립을 별도 판으로 만든다.
    d.rounded_rectangle((5, 25, 350, 399), radius=22, fill=SHADOW)
    d.rounded_rectangle((3, 19, 352, 387), radius=20, fill=WOOD)
    d.rounded_rectangle((7, 23, 348, 383), radius=17, fill=LIGHT)
    for x in range(8, 349, 20):
        d.polygon(((x, 381), (x + 10, 392), (x + 20, 381)), fill=LIGHT)
    d.rounded_rectangle((133, 6, 223, 41), radius=9, fill='#d88d8e', outline=SHADOW, width=3)
    d.rounded_rectangle((153, 0, 203, 23), radius=8, fill='#edb1ad', outline=SHADOW, width=2)
    d.ellipse((174, 10, 182, 18), fill=SHADOW)
    finish(image, 'shopping_panel')


def cart():
    image = canvas((583, 86))
    d = ImageDraw.Draw(image)
    raised(d, image.size, '#b79b68', GREEN, 22, 5)
    d.line((21, 31, 31, 31, 38, 57, 61, 57, 68, 39, 33, 39),
           fill=CREAM, width=4, joint='curve')
    d.ellipse((38, 61, 46, 69), fill=CREAM)
    d.ellipse((56, 61, 64, 69), fill=CREAM)
    finish(image, 'cart_panel')


if __name__ == '__main__':
    timer()
    rice()
    minimap()
    shopping()
    cart()

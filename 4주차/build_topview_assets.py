"""4주차 탑뷰 시안의 고정 크기 에셋을 만든다.

원본 매대 그림은 ``assets/topview/shelf_source.png``에 보관한다. 결과물은
월드의 기존 200 x 560 매대 모듈과 400 x 400 바닥 타일에 맞춘다.
"""
from pathlib import Path
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parent
OUT = ROOT / 'assets' / 'topview'
OUT.mkdir(parents=True, exist_ok=True)


def shelf(name='shelf'):
    source = Image.open(OUT / f'{name}_source.png').convert('RGBA')
    alpha = source.getchannel('A')
    bounds = alpha.point(lambda a: 255 if a > 80 else 0).getbbox()
    if bounds is None:
        raise ValueError('매대 원본에 불투명한 픽셀이 없습니다.')
    source = source.crop(bounds)
    # 기존 게임은 같은 이미지를 3개 이어 1680px 매대를 구성한다.
    # 투명 여백과 실제 가구 너비를 고정해 충돌 범위를 건드리지 않는다.
    source.thumbnail((380, 1080), Image.Resampling.LANCZOS)
    result = Image.new('RGBA', (400, 1120))
    result.alpha_composite(source, ((400 - source.width) // 2, (1120 - source.height) // 2))
    result.save(OUT / f'{name}.png')


def floor():
    source = Image.open(ROOT.parent / '2주차' / 'assets' / 'environment' / 'topview_floor.png').convert('RGB')
    source = source.resize((400, 400), Image.Resampling.LANCZOS)
    pixels = source.load()
    result = Image.new('RGB', (400, 400))
    target = result.load()
    for y in range(400):
        for x in range(400):
            r, g, b = pixels[x, y]
            shift = 7 if (x // 100 + y // 100) % 2 else -5
            # 기존 바닥의 잔질감은 살리고 시안의 세이지 체크 색만 입힌다.
            texture = (r + g + b) / 3 - 217
            target[x, y] = (max(0, min(255, int(202 + shift + texture * .17))),
                            max(0, min(255, int(212 + shift + texture * .16))),
                            max(0, min(255, int(180 + shift + texture * .13))))
    draw = ImageDraw.Draw(result, 'RGBA')
    for edge in range(0, 400, 100):
        draw.line((edge, 0, edge, 399), fill=(96, 118, 85, 28), width=2)
        draw.line((0, edge, 399, edge), fill=(96, 118, 85, 28), width=2)
    d = ImageDraw.Draw(result, 'RGBA')
    for cy in range(45, 400, 100):
        for cx in range(50, 400, 100):
            d.rectangle((cx, cy, cx + 3, cy + 3), fill=(106, 135, 98, 38))
            d.rectangle((cx + 7, cy + 5, cx + 9, cy + 7), fill=(106, 135, 98, 30))
    pixel_mix(result, 5, .32).save(OUT / 'floor.png')


def pixel_mix(image, cell=4, strength=.42):
    """원본 형태·프레임 좌표를 보존하면서 도트 질감을 섞는다."""
    image = image.convert('RGBA')
    small = image.resize((max(1, image.width // cell), max(1, image.height // cell)),
                         Image.Resampling.BOX)
    dots = small.resize(image.size, Image.Resampling.NEAREST)
    mixed = Image.blend(image, dots, strength)
    mixed.putalpha(image.getchannel('A'))
    return mixed


def topview_sheets():
    sources = {
        'characters/player_sheet.png': ROOT.parent / '1주차' / 'player_sheet.png',
        'characters/dokkaebi_sheet.png': ROOT.parent / '1주차' / 'dokkaebi_sheet1.png',
        'characters/dokkaebi_vanish_sheet.png': ROOT.parent / '1주차' / 'dokkaebi_sheet.png',
        'dokkaebi_den.png': ROOT.parent / '2주차' / 'assets' / 'environment' / 'dokkaebi_den.png',
    }
    for target, source in sources.items():
        path = OUT / target
        path.parent.mkdir(parents=True, exist_ok=True)
        pixel_mix(Image.open(source), 4, .45).save(path)
    icons = ROOT.parent / '2주차' / 'assets' / 'icons'
    (OUT / 'icons').mkdir(exist_ok=True)
    for source in icons.glob('*.png'):
        pixel_mix(Image.open(source), 3, .42).save(OUT / 'icons' / source.name)
    rice = ROOT.parent / '3주차' / 'assets' / 'items' / 'baram_tteok'
    (OUT / 'items').mkdir(exist_ok=True)
    for color in ('white', 'green', 'pink'):
        pixel_mix(Image.open(rice / f'baram_tteok_{color}.png'), 3, .48).save(
            OUT / 'items' / f'baram_tteok_{color}.png')


if __name__ == '__main__':
    for name in ('shelf', 'dairy', 'bread', 'drinks', 'ramen', 'snacks'):
        shelf(name)
    floor()
    topview_sheets()

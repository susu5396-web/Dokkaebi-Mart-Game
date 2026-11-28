"""4주차 탑뷰 시안의 고정 크기 에셋을 만든다.

원본 매대 그림은 ``assets/topview/shelf_source.png``에 보관한다. 결과물은
월드의 기존 200 x 560 매대 모듈과 400 x 400 바닥 타일에 맞춘다.
"""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter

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
    result.save(OUT / 'floor.png')


if __name__ == '__main__':
    for name in ('shelf', 'dairy', 'bread', 'drinks', 'ramen', 'snacks'):
        shelf(name)
    floor()

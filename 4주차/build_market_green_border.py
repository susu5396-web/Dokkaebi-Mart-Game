"""바람떡 미니게임 테두리에서 탑뷰용 투명 테두리를 만든다."""

from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter


ROOT = Path(__file__).resolve().parent
SOURCE = ROOT / 'previews' / 'baram_tteok_title_space_design_example.png'
OUTPUT = ROOT / 'assets' / 'topview' / 'ui' / 'market_green_border.png'
SIZE = (1047, 960)


def border_mask(size):
    w, h = size
    mask = Image.new('L', size)
    draw = ImageDraw.Draw(mask)
    # 중앙 제목과 바람떡은 제외하고, 가장자리 장식만 보존한다.
    draw.rectangle((0, 0, w, 61), fill=255)
    draw.rectangle((0, h - 62, w, h), fill=255)
    draw.rectangle((0, 0, 142, h), fill=255)
    draw.rectangle((w - 143, 0, w, h), fill=255)
    draw.rectangle((0, 0, 210, 160), fill=255)
    draw.rectangle((w - 211, 0, w, 160), fill=255)
    draw.rectangle((0, h - 165, 220, h), fill=255)
    draw.rectangle((w - 221, h - 165, w, h), fill=255)
    for x in (290, 1198):
        draw.rectangle((x, 0, x + 78, 130), fill=255)
    for x in (400, 1020):
        draw.rectangle((x, 0, x + 140, 95), fill=255)
    return mask


def resize_border(source, size):
    sw, sh = source.size
    dw, dh = size
    left = right = 178
    top = bottom = 155
    xs = (0, left, sw - right, sw)
    ys = (0, top, sh - bottom, sh)
    dxs = (0, left, dw - right, dw)
    dys = (0, top, dh - bottom, dh)
    result = Image.new('RGBA', size)
    for row in range(3):
        for col in range(3):
            if row == col == 1:
                continue
            piece = source.crop((xs[col], ys[row], xs[col + 1], ys[row + 1]))
            piece = piece.resize((dxs[col + 1] - dxs[col], dys[row + 1] - dys[row]),
                                 Image.Resampling.LANCZOS)
            result.alpha_composite(piece, (dxs[col], dys[row]))
    return result


def main():
    source = Image.open(SOURCE).convert('RGBA')
    rgb = np.asarray(source.convert('RGB')).astype(np.int16)
    # 장식 사이의 크림색 체크 바닥만 투명하게 만든다.
    colored = np.where((rgb[:, :, 2] < 188) | (rgb[:, :, 1] < 190)
                       | (rgb[:, :, 0] < 190), 255, 0).astype('uint8')
    alpha = Image.fromarray(colored, 'L').filter(ImageFilter.MaxFilter(7))
    alpha = Image.fromarray(np.minimum(np.asarray(alpha),
                                       np.asarray(border_mask(source.size))), 'L')
    alpha = alpha.filter(ImageFilter.GaussianBlur(.8))
    source.putalpha(alpha)
    border = resize_border(source, SIZE)
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    border.save(OUTPUT)


if __name__ == '__main__':
    main()

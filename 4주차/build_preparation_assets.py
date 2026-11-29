"""승인된 미니게임 시안에서 정적 화면과 움직이는 UI 조각을 분리한다."""

from pathlib import Path
from math import cos, sin, pi, sqrt
from PIL import Image, ImageDraw, ImageFilter


ROOT = Path(__file__).resolve().parent
PREVIEW = ROOT / 'previews' / 'baram_tteok_minigame_green_frame_flush.png'
DEST = ROOT / 'assets' / 'topview' / 'ui'
TARGET_CENTERS = tuple(.25 + index * .05 for index in range(11))
TARGET_WIDTH = .24
TARGET_WIDTHS = tuple(TARGET_WIDTH - .03 * attempt for attempt in range(5))


def track_point(position):
    """바늘의 각도와 바람떡 위에 그려진 곡선의 교점을 구한다."""
    angle = pi * (1 - position)
    horizontal, vertical = cos(angle), sin(angle)
    a = .00131 * horizontal * horizontal
    radius = ((sqrt(vertical * vertical + 4 * a * 391) - vertical) / (2 * a)
              if a > 1e-8 else 391 / vertical)
    x = 765 + radius * horizontal
    return x, 663 - radius * vertical


def save_target(index, center, width=TARGET_WIDTH, attempt=0):
    scale = 3
    points = [(round(x * scale), round(y * scale))
              for x, y in (track_point(center - width / 2 + width * step / 80)
                           for step in range(81))]
    layer = Image.new('RGBA', (1550 * scale, 1015 * scale))
    glow = Image.new('RGBA', layer.size)
    ImageDraw.Draw(glow).line(points, fill=(104, 255, 28, 160), width=42 * scale,
                              joint='curve')
    layer.alpha_composite(glow.filter(ImageFilter.GaussianBlur(11 * scale)))
    draw = ImageDraw.Draw(layer)
    draw.line(points, fill=(252, 255, 195, 255), width=31 * scale, joint='curve')
    draw.line(points, fill=(37, 212, 18, 255), width=25 * scale, joint='curve')
    draw.line(points, fill=(80, 255, 27, 255), width=17 * scale, joint='curve')
    for end in (points[0], points[-1]):
        x, y = end
        draw.ellipse((x-13*scale, y-13*scale, x+13*scale, y+13*scale),
                     fill=(46, 227, 16, 255), outline=(252, 255, 195, 255), width=3*scale)
    layer = layer.resize((1550, 1015), Image.Resampling.LANCZOS)
    name = (f'preparation_target_{index:02d}.png' if attempt == 0
            else f'preparation_target_{attempt}_{index:02d}.png')
    layer.crop((320, 215, 1230, 515)).save(DEST / name)


def main():
    DEST.mkdir(parents=True, exist_ok=True)
    # 승인된 제목·버튼·원 5개 시안을 그대로 사용한다.
    image = Image.open(
        ROOT / 'previews' / 'baram_tteok_title_space_design_example.png').convert('RGBA')
    clean_track = Image.open(
        ROOT / 'previews' / 'baram_tteok_minigame_white_no_target.png').convert('RGBA')
    target_mask = Image.new('L', image.size)
    ImageDraw.Draw(target_mask).rectangle((580, 239, 960, 335), fill=255)
    image = Image.composite(clean_track, image,
                            target_mask.filter(ImageFilter.GaussianBlur(7)))
    # 예시의 첫 체크는 런타임에서만 표시한다. 두 번째 빈 원의 안쪽을 복제한다.
    empty_inner = image.crop((677, 788, 711, 822))
    inner_mask = Image.new('L', empty_inner.size)
    ImageDraw.Draw(inner_mask).ellipse((1, 1, 32, 32), fill=255)
    image.paste(empty_inner, (597, 788), inner_mask.filter(ImageFilter.GaussianBlur(2)))
    image.save(DEST / 'preparation_background.png')

    original = Image.open(PREVIEW).convert('RGBA')
    pivot = original.crop((713, 611, 817, 715))
    mask = Image.new('L', pivot.size)
    ImageDraw.Draw(mask).ellipse((1, 1, 102, 102), fill=255)
    pivot.putalpha(mask)
    pivot.save(DEST / 'preparation_pivot.png')

    scale = 4
    needle = Image.new('RGBA', (100 * scale, 430 * scale))
    shadow = Image.new('RGBA', needle.size)
    draw = ImageDraw.Draw(shadow)
    draw.polygon([(50*scale, 2*scale), (67*scale, 410*scale),
                  (32*scale, 410*scale)], fill=(95, 33, 4, 115))
    shadow = shadow.filter(ImageFilter.GaussianBlur(7 * scale))
    needle.alpha_composite(shadow, (3*scale, 4*scale))
    draw = ImageDraw.Draw(needle)
    draw.polygon([(50*scale, 1*scale), (68*scale, 410*scale),
                  (31*scale, 410*scale)], fill=(177, 43, 20, 255))
    draw.polygon([(50*scale, 8*scale), (62*scale, 405*scale),
                  (40*scale, 405*scale)], fill=(246, 70, 38, 255))
    draw.line([(49*scale, 15*scale), (57*scale, 395*scale)],
              fill=(255, 169, 98, 230), width=2*scale)
    needle.resize((100, 430), Image.Resampling.LANCZOS).save(DEST / 'preparation_needle.png')

    dot = Image.new('RGBA', (48*scale, 48*scale))
    draw = ImageDraw.Draw(dot)
    draw.ellipse((1*scale, 1*scale, 47*scale, 47*scale), fill=(24, 73, 37))
    draw.ellipse((5*scale, 5*scale, 43*scale, 43*scale), fill=(224, 238, 202))
    draw.line([(13*scale, 24*scale), (21*scale, 32*scale), (36*scale, 16*scale)],
              fill=(39, 120, 51), width=5*scale, joint='curve')
    dot.resize((48, 48), Image.Resampling.LANCZOS).save(DEST / 'preparation_success_dot.png')

    for attempt, width in enumerate(TARGET_WIDTHS):
        for index, center in enumerate(TARGET_CENTERS):
            save_target(index, center, width, attempt)


if __name__ == '__main__':
    main()

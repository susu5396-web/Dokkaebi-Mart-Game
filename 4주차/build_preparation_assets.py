"""승인된 미니게임 시안에서 정적 화면과 움직이는 UI 조각을 분리한다."""

from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter


ROOT = Path(__file__).resolve().parent
PREVIEW = ROOT / 'previews' / 'baram_tteok_minigame_green_frame_flush.png'
DEST = ROOT / 'assets' / 'topview' / 'ui'
PIVOT = (765, 663)


def main():
    DEST.mkdir(parents=True, exist_ok=True)
    background = ROOT / 'previews' / 'baram_tteok_minigame_needleless.png'
    image = Image.open(background).convert('RGBA')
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

    dot = Image.new('RGBA', (42*scale, 42*scale))
    draw = ImageDraw.Draw(dot)
    draw.ellipse((4*scale, 4*scale, 38*scale, 38*scale), fill=(41, 107, 48))
    draw.ellipse((8*scale, 8*scale, 34*scale, 34*scale), fill=(93, 181, 67))
    dot.resize((42, 42), Image.Resampling.LANCZOS).save(DEST / 'preparation_success_dot.png')


if __name__ == '__main__':
    main()

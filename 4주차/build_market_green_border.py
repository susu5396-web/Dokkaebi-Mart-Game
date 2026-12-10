"""게임 화면 비율로 생성한 테두리를 실제 플레이 영역 크기로 저장한다."""

from pathlib import Path

from PIL import Image


ROOT = Path(__file__).resolve().parent
SOURCE = ROOT / 'assets' / 'topview' / 'ui' / 'market_green_border_source.png'
OUTPUT = ROOT / 'assets' / 'topview' / 'ui' / 'market_green_border.png'
SIZE = (1047, 960)


def main():
    source = Image.open(SOURCE).convert('RGBA')
    source.resize(SIZE, Image.Resampling.LANCZOS).save(OUTPUT)


if __name__ == '__main__':
    main()

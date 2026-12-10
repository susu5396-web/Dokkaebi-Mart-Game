"""Capture one real SDL frame for visual comparison; does not run gameplay tests."""
import argparse
import ctypes
import sys
from pathlib import Path

import pico2d as p
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / '1주차'), str(ROOT / '2주차')]
from market import Market
from market_art import SCREEN_W, SCREEN_H, renderer
from market_state import MarketState


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--x', type=float, default=100)
    parser.add_argument('--y', type=float, default=1950)
    parser.add_argument('--output', type=Path,
                        default=ROOT / '4주차/previews/reference_rebuild.png')
    args = parser.parse_args()
    p.open_canvas(950, 622)
    try:
        p.SDL_RenderSetLogicalSize(renderer(), SCREEN_W, SCREEN_H)
        market = Market()
        market.state = MarketState(12)
        market.actor.x, market.actor.y = args.x, args.y
        market.state.cart.owner = market.actor
        market.state.cart.follow(market.actor)
        market.draw()
        width, height = ctypes.c_int(), ctypes.c_int()
        p.SDL_GetRendererOutputSize(renderer(), ctypes.byref(width), ctypes.byref(height))
        pixels = (ctypes.c_ubyte * (width.value * height.value * 4))()
        result = p.SDL_RenderReadPixels(renderer(), None, p.SDL_PIXELFORMAT_ABGR8888,
                                       pixels, width.value * 4)
        if result != 0:
            raise RuntimeError('Could not capture SDL rendering')
        args.output.parent.mkdir(parents=True, exist_ok=True)
        Image.frombytes('RGBA', (width.value, height.value), bytes(pixels)).save(args.output)
        print(args.output)
    finally:
        p.close_canvas()


if __name__ == '__main__':
    main()

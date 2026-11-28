"""Actual-gameplay preview: same camera, collision geometry and UI data."""
import sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / '1주차'), str(ROOT / '2주차')]
import market
import market_view
import market_hud
from render_topview_preview import main
from market_art import Art, renderer
import pico2d as p
import ctypes


def draw_preview_shelf(self, category, rect):
    names = ('dairy', 'bread', 'drinks', 'ramen', 'snacks')
    key = 'preview_shelf_' + names[category]
    if key not in self.images:
        path = ROOT / '4주차/previews/long_shelves' / (names[category] + '.png')
        self.images[key] = p.load_image(str(path))
        p.SDL_SetTextureScaleMode(self.images[key].texture, p.SDL_ScaleModeNearest)
    target = p.SDL_Rect(*map(int, rect))
    p.SDL_RenderCopy(renderer(), self.images[key].texture, None, ctypes.byref(target))

Art.draw_shelf_sprite = draw_preview_shelf

source = (ROOT / '2주차/market_view.py').read_text(encoding='utf-8-sig')
start = source.index('    # UI가 놓인')
end = source.index('    cx, cy = top_camera(actor)', start)
source = source[:start] + "    box((0, 0, SCREEN_W, SCREEN_H), (232, 227, 206))\n" + source[end:]
source = source.replace("""        for part in range(3):
            art.draw_shelf_sprite(category,
                     (x - cx, y + part * h / 3 - cy, w, h / 3))""",
                     "        art.draw_shelf_sprite(category, (x - cx, y - cy, w, h))")
source = source.replace("(VIEW_W / 2 - 160, TOP_WORLD_H - 65, 320, 38)", "(16, 112, 290, 44)")
source = source.replace("VIEW_W / 2, TOP_WORLD_H - 46, 21", "161, 134, 26")
exec(compile(source, '<preview-world>', 'exec'), market_view.__dict__)
market.draw_world = market_view.draw_world

source = (ROOT / '2주차/market_hud.py').read_text(encoding='utf-8-sig')
source = source.replace("cream, ink, green = (255, 240, 207), (75, 58, 42), (53, 77, 57)", """cream, ink, green = (255, 240, 207), (75, 58, 42), (53, 77, 57)
        box((VIEW_W, 0, SCREEN_W - VIEW_W, SCREEN_H), (225, 219, 190))
        box((VIEW_W + 8, 8, SCREEN_W - VIEW_W - 16, SCREEN_H - 16), (247, 238, 213))
        box((VIEW_W, 0, 3, SCREEN_H), (162, 151, 120))
        box((0, 845, VIEW_W, SCREEN_H - 845), (232, 227, 206))
        box((0, 845, VIEW_W, 3), (162, 151, 120))""")
source = source.replace('1091, 286, 356, 417', '1059, 286, 396, 548')
source = source.replace("lx + 80, ly + 57, 25", "lx + 125, ly + 72, 32")
source = source.replace("lx + lw - 55, ly + 57, 24", "lx + lw - 55, ly + 72, 30")
source = source.replace('ly + 112 + index * 54', 'ly + 142 + index * 78')
source = source.replace('(lx + 50, cy - 23, 45, 44)', '(lx + 51, cy - 29, 55, 58)')
source = source.replace('lx + 197, cy, 178, 19', 'lx + 214, cy, 196, 28')
source = source.replace('lx + lw - 34, cy, 19', 'lx + lw - 34, cy, 27')
source = source.replace('cy + 26, lw - 48', 'cy + 39, lw - 48')
source = source.replace("'week4/topview/ui/rice_panel', (258, 27, 303, 60)", "'week4/topview/ui/rice_panel', (258, 27, 303, 60)")
source = source.replace("sx + 53, sy + 53, 17", "sx + 53, sy + 53, 23")
a = source.index('        rounded((16, SCREEN_H - 43')
b = source.index('\n    def draw(self, art', a)
source = source[:a] + """        art.text('조작 안내', 25, 874, 24, green)
        art.text('WASD 이동   Shift 달리기', 25, 907, 23, ink)
        art.text('E 매대   Space 떡   Esc 로비', 25, 937, 23, ink)
""" + source[b:]
source = source.replace(
    '            art.lines(product.name, lx + 214, cy, 196, 28, color=ink)',
    """            words = product.name.rsplit(' ', 1)
            if len(product.name) > 7 and len(words) == 2:
                for row, word in enumerate(words):
                    art.text(word, lx + 214, cy - 15 + row * 31, 28,
                             ink, center=True, max_width=196)
            else:
                art.text(product.name, lx + 214, cy, 28,
                         ink, center=True, max_width=196)""")
exec(compile(source, '<preview-hud>', 'exec'), market_hud.__dict__)
market.MarketHUD = market_hud.MarketHUD

if __name__ == '__main__':
    main()

"""Refined reference-style mockup rendered by the real gameplay camera."""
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


def draw_preview_decor(self, name, rect):
    key = 'preview_decor_' + name
    if key not in self.images:
        path = ROOT / '4주차/previews/decor' / (name + '.png')
        self.images[key] = p.load_image(str(path))
        p.SDL_SetTextureScaleMode(self.images[key].texture, p.SDL_ScaleModeNearest)
    target = p.SDL_Rect(*map(int, rect))
    p.SDL_RenderCopy(renderer(), self.images[key].texture, None, ctypes.byref(target))

Art.draw_preview_decor = draw_preview_decor

source = (ROOT / '2주차/market_view.py').read_text(encoding='utf-8-sig')
start = source.index('    # UI가 놓인')
end = source.index('    cx, cy = top_camera(actor)', start)
source = source[:start] + "    box((0, 0, SCREEN_W, SCREEN_H), (232, 227, 206))\n" + source[end:]
source = source.replace("""        for part in range(3):
            art.draw_shelf_sprite(category,
                     (x - cx, y + part * h / 3 - cy, w, h / 3))""",
                     "        art.draw_shelf_sprite(category, (x - cx, y - cy, w, h))")
source = source.replace(
    "        art.draw_shelf_sprite(category, (x - cx, y - cy, w, h))",
    """        art.draw_shelf_sprite(category, (x - cx, y - cy, w, h))
        # Flowers attach to the shelf's existing solid rail, never the aisle floor.
        for bay in (1, 2):
            trim_y = y + bay * h / 3 - cy
            art.draw_preview_decor('daisy', (x + 1 - cx, trim_y - 22, 47, 40))
            art.draw_preview_decor('daisy', (x + w - 48 - cx, trim_y - 22, 47, 40))""")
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
source = source.replace(
    "        art.draw('week4/topview/ui/map_panel', MAP_RECT, fit=False)",
    """        art.draw('week4/topview/ui/map_panel', MAP_RECT, fit=False)
        rounded((mx + 55, my + 10, mw - 110, 37), (55, 82, 57), 13)
        art.text('마트 지도', mx + mw / 2, my + 29, 25, (255, 244, 215), center=True)""")
source = source.replace(
    "        art.draw('week4/topview/ui/shopping_panel', (lx, ly, lw, lh), fit=False)",
    """        art.draw('week4/topview/ui/shopping_panel', (lx, ly, lw, lh), fit=False)
        rounded((lx + 17, ly + 47, lw - 34, 56), (68, 100, 61), 16)""")
source = source.replace(
    "            complete = state.inventory.get(pid, 0) >= count",
    """            rounded((lx + 14, cy - 36, lw - 28, 72), (255, 250, 236), 11)
            complete = state.inventory.get(pid, 0) >= count""", 1)

source = source.replace("lx + 80, ly + 57, 25", "lx + 125, ly + 72, 32")
source = source.replace("lx + lw - 55, ly + 57, 24", "lx + lw - 55, ly + 72, 30")
source = source.replace('lx + 125, ly + 72, 32, ink', 'lx + 125, ly + 74, 32, cream')
source = source.replace('lx + lw - 55, ly + 72, 30, ink', 'lx + lw - 55, ly + 74, 30, cream')
source = source.replace('ly + 112 + index * 54', 'ly + 142 + index * 78')
source = source.replace('(lx + 50, cy - 23, 45, 44)', '(lx + 51, cy - 29, 55, 58)')
source = source.replace('lx + 197, cy, 178, 19', 'lx + 214, cy, 196, 28')
source = source.replace('lx + lw - 34, cy, 19', 'lx + lw - 34, cy, 27')
source = source.replace('cy + 26, lw - 48', 'cy + 39, lw - 48')
source = source.replace('label_y - cy, 21,', 'label_y - cy, 27,')
source = source.replace("'week4/topview/ui/rice_panel', (258, 27, 303, 60)", "'week4/topview/ui/rice_panel', (258, 27, 303, 60)")
source = source.replace("sx + 53, sy + 53, 17", "sx + 53, sy + 53, 23")
a = source.index('        rounded((16, SCREEN_H - 43')
b = source.index('\n    def draw(self, art', a)
source = source[:a] + """        rounded((12, 857, 413, 94), (63, 91, 57), 16)
        rounded((18, 863, 401, 82), (78, 108, 67), 12)
        art.text('조작 안내', 31, 878, 25, cream)
        art.text('WASD 이동   Shift 달리기', 31, 908, 23, cream)
        art.text('E 매대   Space 떡   Esc 로비', 31, 936, 23, cream)
        art.draw_preview_decor('pot', (1310, 833, 100, 109))
        art.draw_preview_decor('daisy', (1054, 274, 55, 42))
        art.draw_preview_decor('daisy', (1372, 813, 55, 42))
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

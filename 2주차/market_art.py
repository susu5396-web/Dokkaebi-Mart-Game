"""장보기 전용 좌상단 좌표 렌더링과 에셋 캐시."""
import ctypes
from pathlib import Path
import pico2d as p
from PIL import Image

ROOT = Path(__file__).resolve().parent
ASSETS = ROOT / 'assets'
WEEK3_ASSETS = ROOT.parent / '3주차' / 'assets'
WEEK4_ASSETS = ROOT.parent / '4주차' / 'assets'
SCREEN_W, SCREEN_H = 1467, 960
VIEW_W, VIEW_H = 1047, 890
INK = (40, 61, 83)
GAME_FONT = ROOT.parent / 'assets/fonts/Jua-Regular.ttf'


def product_lines(value, width, measure):
    """Keep product words intact; shrink a single long word instead of splitting it."""
    words = value.split()
    if len(words) < 2 or measure(value) <= width:
        return (value,)
    options = [(' '.join(words[:cut]), ' '.join(words[cut:]))
               for cut in range(1, len(words))]
    return min(options, key=lambda pair: (
        max(measure(pair[0]), measure(pair[1])) > width,
        max(measure(pair[0]), measure(pair[1])),
        abs(measure(pair[0]) - measure(pair[1]))))


def renderer():
    return p.open_canvas.__globals__['renderer']


def box(rect, color):
    p.SDL_SetRenderDrawColor(renderer(), *color, 255)
    r = p.SDL_Rect(*map(int, rect))
    p.SDL_RenderFillRect(renderer(), ctypes.byref(r))


def overlay(rect, color, alpha):
    """Blend a translucent color over an area already drawn on screen."""
    p.SDL_SetRenderDrawBlendMode(renderer(), p.SDL_BLENDMODE_BLEND)
    p.SDL_SetRenderDrawColor(renderer(), *color, alpha)
    r = p.SDL_Rect(*map(int, rect))
    p.SDL_RenderFillRect(renderer(), ctypes.byref(r))
    p.SDL_SetRenderDrawBlendMode(renderer(), p.SDL_BLENDMODE_NONE)


def clip(rect=None):
    r = p.SDL_Rect(*map(int, rect)) if rect else None
    p.SDL_RenderSetClipRect(renderer(), ctypes.byref(r) if r else None)


class Art:
    def __init__(self):
        self.images, self.bounds, self.fonts = {}, {}, {}
        self.sources, self.thumbnails = {}, {}

    def draw_shelf_sprite(self, category, rect):
        """Draw a category shelf at its original aspect ratio, centered on the world shelf."""
        names = ('dairy', 'bread', 'drinks', 'ramen', 'snacks')
        name = f'week4/topview/{names[category]}_shelf_green'
        image = self.image(name)
        x, y, w, h = rect
        natural_w = h * image.w / image.h
        self.draw(name, (x + (w - natural_w) / 2, y, natural_w, h))

    def draw_region(self, name, source, rect):
        """Render an atlas region without creating or modifying image files."""
        image = self.image(name)
        src = p.SDL_Rect(*map(int, source))
        dst = p.SDL_Rect(*map(int, rect))
        p.SDL_RenderCopy(renderer(), image.texture, ctypes.byref(src), ctypes.byref(dst))

    def image(self, name):
        if name not in self.images:
            if name.startswith('week3/'):
                path = WEEK3_ASSETS / name[6:]
            elif name.startswith('week4/'):
                path = WEEK4_ASSETS / name[6:]
            else:
                path = ASSETS / name
            path = path.with_suffix('.png')
            self.images[name] = p.load_image(str(path))
            scale_mode = (p.SDL_ScaleModeNearest if name.startswith('week4/topview/')
                          and '/ui/' not in name and not name.endswith('warm_checker_floor')
                          else p.SDL_ScaleModeLinear)
            p.SDL_SetTextureScaleMode(self.images[name].texture, scale_mode)
            with Image.open(path) as im:
                if (name.startswith(('icons/', 'ui/', 'week3/ui/', 'week4/topview/list_icons/'))
                        or name.endswith(('_shelf_green', 'status_clock_clear', 'status_clock_lobby',
                                           'checkout_flower', 'flower_fence'))):
                    self.sources[name] = im.convert('RGBA')
                # 생성 PNG의 거의 투명한 외곽 점 때문에 매대 크기가 줄지 않게 한다.
                self.bounds[name] = (im.getchannel('A').point(lambda alpha: 255 if alpha > 128 else 0).getbbox()
                                     if im.mode == 'RGBA' else (0, 0, im.width, im.height))
        return self.images[name]

    def draw(self, name, rect, trim=False, fit=True, color_mod=None):
        image = self.image(name)
        bounds = self.bounds[name] if trim else (0, 0, image.w, image.h)
        a, b, c, d = bounds
        x, y, w, h = rect
        if fit:
            scale = min(w / (c - a), h / (d - b))
            nw, nh = (c - a) * scale, (d - b) * scale
            x, y, w, h = x + (w - nw) / 2, y + (h - nh) / 2, nw, nh
        src = p.SDL_Rect(a, b, c - a, d - b)
        dst = p.SDL_Rect(*map(int, (x, y, w, h)))
        if name in self.sources:
            # GPU의 한 번짜리 선형 축소 대신 실제 화면 해상도로 필터링한다.
            sx, sy = ctypes.c_float(), ctypes.c_float()
            p.SDL_RenderGetScale(renderer(), ctypes.byref(sx), ctypes.byref(sy))
            size = (max(1, round(w * sx.value)), max(1, round(h * sy.value)))
            key = name, bounds, size
            if key not in self.thumbnails:
                source = self.sources[name].crop(bounds)
                # 알파를 미리 곱해 투명 가장자리에 검은 테두리가 생기지 않게 한다.
                thumb = source.convert('RGBa').resize(size, Image.Resampling.LANCZOS).convert('RGBA')
                pixels = ctypes.create_string_buffer(thumb.tobytes())
                surface = p.SDL_CreateRGBSurfaceFrom(pixels, *size, 32, size[0] * 4,
                                                     0xFF, 0xFF00, 0xFF0000, 0xFF000000)
                texture = p.SDL_CreateTextureFromSurface(renderer(), surface)
                p.SDL_FreeSurface(surface)
                p.SDL_SetTextureBlendMode(texture, p.SDL_BLENDMODE_BLEND)
                p.SDL_SetTextureScaleMode(texture, p.SDL_ScaleModeLinear)
                self.thumbnails[key] = p.Image(texture)
            p.SDL_RenderCopy(renderer(), self.thumbnails[key].texture, None, ctypes.byref(dst))
            return
        if color_mod is not None:
            p.SDL_SetTextureColorMod(image.texture, *color_mod)
        try:
            p.SDL_RenderCopy(renderer(), image.texture, ctypes.byref(src), ctypes.byref(dst))
        finally:
            if color_mod is not None:
                p.SDL_SetTextureColorMod(image.texture, 255, 255, 255)

    def font(self, size, bold=False, regular=False):
        key = size, bold, regular
        if key not in self.fonts:
            self.fonts[key] = p.load_font(str(GAME_FONT), size)
        return self.fonts[key]

    def text_width(self, value, size, bold=False, regular=False):
        sx, sy = ctypes.c_float(), ctypes.c_float()
        p.SDL_RenderGetScale(renderer(), ctypes.byref(sx), ctypes.byref(sy))
        scale = max(.01, sy.value)
        font = self.font(max(1, round(size * scale)), bold, regular)
        w, h = ctypes.c_int(), ctypes.c_int()
        p.TTF_SizeUTF8(font.font, value.encode('utf-8'), ctypes.byref(w), ctypes.byref(h))
        return w.value / scale

    def text(self, value, x, y, size=18, color=INK, center=False, max_width=None, bold=False, regular=False):
        # 모든 글자를 실제 출력 크기로 래스터화해 논리 화면 축소에 따른 획 손실을 줄인다.
        scale = 1.0
        sx, sy = ctypes.c_float(), ctypes.c_float()
        p.SDL_RenderGetScale(renderer(), ctypes.byref(sx), ctypes.byref(sy))
        scale = max(.01, sy.value)
        font = self.font(max(1, round(size * scale)), bold, regular)
        def width():
            w, h = ctypes.c_int(), ctypes.c_int()
            p.TTF_SizeUTF8(font.font, value.encode('utf-8'), ctypes.byref(w), ctypes.byref(h))
            return w.value / scale
        while max_width and width() > max_width and size > 11:
            size -= 1
            font = self.font(max(1, round(size * scale)), bold, regular)
        if center:
            x -= width() / 2
        surface = p.TTF_RenderUTF8_Blended(font.font, value.encode('utf-8'), p.SDL_Color(*color, 255))
        texture = p.SDL_CreateTextureFromSurface(renderer(), surface)
        w, h = surface.contents.w / scale, surface.contents.h / scale
        p.SDL_FreeSurface(surface)
        try:
            p.SDL_SetTextureScaleMode(texture, p.SDL_ScaleModeNearest)
            dst = p.SDL_Rect(round(x), round(y - h / 2), round(w), round(h))
            p.SDL_RenderCopy(renderer(), texture, None, ctypes.byref(dst))
        finally:
            p.SDL_DestroyTexture(texture)
        return

    def lines(self, value, x, y, width, size=16, color=INK, bold=False, regular=False):
        lines = product_lines(value, width,
                              lambda part: self.text_width(part, size, bold, regular))
        if len(lines) == 1:
            self.text(lines[0], x, y, size, color, True, width, bold, regular)
        else:
            self.text(lines[0], x, y - size * .55, size, color, True, width, bold, regular)
            self.text(lines[1], x, y + size * .55, size, color, True, width, bold, regular)

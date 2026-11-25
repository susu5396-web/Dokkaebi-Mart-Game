"""플레이어의 실제 이동 경로를 따라가는 독립 카트."""
from math import hypot
from market_world import can_stand

CART_DISTANCE = 60


class Cart:
    def __init__(self, actor):
        self.reset(actor)

    def reset(self, actor):
        dx, dy = {'up': (0, 1), 'down': (0, -1),
                  'left': (1, 0), 'right': (-1, 0)}[actor.direction]
        x, y = actor.x + dx * CART_DISTANCE, actor.y + dy * CART_DISTANCE
        self.x, self.y = (x, y) if can_stand(x, y, 24) else (actor.x, actor.y)
        self.direction = actor.direction
        self.trail = [(self.x, self.y), (actor.x, actor.y)]

    def follow(self, actor):
        target = (actor.x, actor.y)
        if target == self.trail[-1]:
            return
        self.trail.append(target)
        remaining = CART_DISTANCE
        for i in range(len(self.trail) - 1, 0, -1):
            end, start = self.trail[i], self.trail[i - 1]
            length = hypot(end[0] - start[0], end[1] - start[1])
            if length >= remaining and length > 0:
                fraction = remaining / length
                self.x = end[0] + (start[0] - end[0]) * fraction
                self.y = end[1] + (start[1] - end[1]) * fraction
                dx, dy = end[0] - start[0], end[1] - start[1]
                self.direction = ('right' if dx > 0 else 'left') if abs(dx) > abs(dy) else ('down' if dy > 0 else 'up')
                self.trail = [(self.x, self.y)] + self.trail[i:]
                return
            remaining -= length


class CartSprite:
    def __init__(self):
        import pico2d as p
        from PIL import Image
        from market_art import WEEK3_ASSETS
        path = WEEK3_ASSETS / 'characters/cart_sheet.png'
        self.image = p.load_image(str(path))
        p.SDL_SetTextureScaleMode(self.image.texture, p.SDL_ScaleModeLinear)
        self.frames = []
        with Image.open(path) as sheet:
            for col in range(3):
                left, right = round(col * sheet.width / 3), round((col + 1) * sheet.width / 3)
                alpha = sheet.getchannel('A').crop((left, 0, right, sheet.height))
                a, b, c, d = alpha.point(lambda v: 255 if v > 128 else 0).getbbox()
                self.frames.append((left + a, b, c - a, d - b))
        self.scale = 90 / max(frame[3] for frame in self.frames)

    def draw(self, cart, x, y):
        import ctypes
        import pico2d as p
        from market_art import renderer
        a, b, w, h = self.frames[{'up': 0, 'right': 1, 'left': 1, 'down': 2}[cart.direction]]
        src = p.SDL_Rect(a, b, w, h)
        dst = p.SDL_Rect(round(x - w * self.scale / 2), round(y - h * self.scale / 2),
                         round(w * self.scale), round(h * self.scale))
        flip = p.SDL_FLIP_HORIZONTAL if cart.direction == 'right' else p.SDL_FLIP_NONE
        p.SDL_RenderCopyEx(renderer(), self.image.texture, ctypes.byref(src), ctypes.byref(dst), 0, None, flip)

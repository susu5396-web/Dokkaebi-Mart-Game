"""소유자의 정면에 배치되는 독립 카트와 상품 데이터."""
from market_world import can_stand

CART_DISTANCE = 60


class Cart:
    def __init__(self, actor):
        self.inventory = {}
        self.owner = actor
        self.reset(actor)

    def reset(self, actor):
        self.follow(actor)

    def follow(self, actor):
        # 방향 전환 즉시 전방으로 배치한다. 매대 앞에서는 간격만 줄인다.
        dx, dy = {'up': (0, -1), 'down': (0, 1),
                  'left': (-1, 0), 'right': (1, 0)}[actor.direction]
        distance = CART_DISTANCE
        while distance > 0 and not can_stand(actor.x + dx * distance, actor.y + dy * distance, 24):
            distance -= 1
        self.x, self.y = actor.x + dx * distance, actor.y + dy * distance
        self.direction = actor.direction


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
        a, b, w, h = self.frames[{'up': 2, 'right': 1, 'left': 1, 'down': 0}[cart.direction]]
        src = p.SDL_Rect(a, b, w, h)
        dst = p.SDL_Rect(round(x - w * self.scale / 2), round(y - h * self.scale / 2),
                         round(w * self.scale), round(h * self.scale))
        flip = p.SDL_FLIP_HORIZONTAL if cart.direction == 'left' else p.SDL_FLIP_NONE
        p.SDL_RenderCopyEx(renderer(), self.image.texture, ctypes.byref(src), ctypes.byref(dst), 0, None, flip)

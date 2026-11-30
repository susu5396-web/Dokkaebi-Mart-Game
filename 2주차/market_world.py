"""긴 매대 다섯 개와 넓은 통로. 모든 좌표는 좌상단 원점이다."""
from dataclasses import dataclass

WORLD_W, WORLD_H = 2200, 2540
SHELF_TOP, SHELF_HEIGHT, SHELF_WIDTH = 200, 1680, 200
SECTION_HEIGHT = SHELF_HEIGHT / 8
SHELVES = tuple((200 + i * 400, SHELF_TOP, SHELF_WIDTH, SHELF_HEIGHT)
                for i in range(5))
CHECKOUT = (45.5, 2140, 299, 184)
CHECKOUT_RANGE = 55
CART_DEPOT = (460, 2400)
DEPOT_RANGE = 130

DOKKAEBI_DEN = (2010, 15, 180, 170)
DOKKAEBI_LOWER_DEN = (2010, WORLD_H - 185, 180, 170)


def dokkaebi_dens(stage):
    return (DOKKAEBI_DEN, DOKKAEBI_LOWER_DEN) if stage == 2 else (DOKKAEBI_DEN,)


PLAYER_WALK_SPEED, PLAYER_RUN_SPEED = 300, 420
DOKKAEBI_SPEED = 345
DOKKAEBI_FLEE_SPEED = 225
AISLE_CENTERS = tuple(100 + i * 400 for i in range(6))


def contains(rect, x, y):
    a, b, w, h = rect
    return a <= x < a + w and b <= y < b + h


def can_stand(x, y, radius=43):
    if not (radius <= x <= WORLD_W - radius and radius <= y <= WORLD_H - radius):
        return False
    return not any(a - radius < x < a + w + radius and
                   b - radius < y < b + h + radius
                   for a, b, w, h in (*SHELVES, CHECKOUT))


@dataclass
class Actor:
    x: float = 100
    y: float = 1950
    direction: str = 'up'
    moving: bool = False
    running: bool = False
    animation: float = 0

    def move(self, dx, dy, dt, running=False, speed=None):
        length = (dx * dx + dy * dy) ** 0.5
        self.moving = False
        self.running = running
        if not length:
            self.animation = 0
            return
        self.direction = ('right' if dx > 0 else 'left') if abs(dx) > abs(dy) else ('down' if dy > 0 else 'up')
        if speed is None:
            speed = PLAYER_RUN_SPEED if running else PLAYER_WALK_SPEED
        distance = speed * min(dt, 0.05)
        nx, ny = self.x + dx / length * distance, self.y + dy / length * distance
        old = self.x, self.y
        in_aisle = SHELF_TOP - 43 < self.y < SHELF_TOP + SHELF_HEIGHT + 43
        entering = SHELF_TOP - 43 < ny < SHELF_TOP + SHELF_HEIGHT + 43
        if in_aisle or entering:
            center = min(AISLE_CENTERS, key=lambda value: abs(value - self.x))
            if abs(center - self.x) <= 60:
                nx = center
            elif entering:
                ny = self.y
        if can_stand(nx, self.y):
            self.x = nx
        if can_stand(self.x, ny):
            self.y = ny
        self.moving = old != (self.x, self.y)
        self.animation += dt * (12 if running else 8)

    def at_checkout(self):
        x, y, w, h = CHECKOUT
        dx = max(x - self.x, 0, self.x - (x + w))
        dy = max(y - self.y, 0, self.y - (y + h))
        return dx * dx + dy * dy <= CHECKOUT_RANGE ** 2

    def nearby(self):
        candidates = []
        for i, (x, y, w, h) in enumerate(SHELVES):
            if y <= self.y < y + h:
                side = -1 if self.x < x else 1
                distance = x - self.x if side == -1 else self.x - x - w
                if 0 <= distance <= 115:
                    facing = self.direction == ('right' if side == -1 else 'left')
                    candidates.append((not facing, distance, i, side))
        if not candidates:
            return None
        _, _, category, side = min(candidates)
        section = min(7, int((self.y - SHELF_TOP) / SECTION_HEIGHT))
        return category, section, side

    def align(self, category, section, side):
        x, _, w, _ = SHELVES[category]
        nx = x - 100 if side < 0 else x + w + 100
        ny = SHELF_TOP + (section + 0.5) * SECTION_HEIGHT
        if not can_stand(nx, ny):
            return False
        self.x, self.y = nx, ny
        self.direction = 'right' if side < 0 else 'left'
        return True


def camera(actor, width, height):
    return (max(0, min(WORLD_W - width, actor.x - width / 2)),
            max(0, min(WORLD_H - height, actor.y - height / 2)))

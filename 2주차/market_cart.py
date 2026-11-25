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

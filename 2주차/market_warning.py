"""월드 거리 기준 접근 경고. 매대 너머 접근도 감지한다."""
from math import hypot

WARNING_ENTER_RADIUS = 300
WARNING_EXIT_RADIUS = 350
WARNING_BLINK_PERIOD = .6


class ProximityWarning:
    def __init__(self):
        self.active = False
        self.elapsed = 0.0

    def update(self, dt, actor, enemies):
        radius = WARNING_EXIT_RADIUS if self.active else WARNING_ENTER_RADIUS
        nearby = any(enemy.phase == 'active' and
                     hypot(enemy.x - actor.x, enemy.y - actor.y) <= radius
                     for enemy in enemies)
        self.elapsed = self.elapsed + dt if nearby and self.active else 0.0
        self.active = nearby

    @property
    def visible(self):
        return self.active and self.elapsed % WARNING_BLINK_PERIOD < WARNING_BLINK_PERIOD / 2

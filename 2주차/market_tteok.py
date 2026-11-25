"""한 판의 바람떡 수량, 바닥 배치와 유인 설정."""
from dataclasses import dataclass


LURE_RADIUS = 350
EATING_SECONDS = 3.0
EAT_DISTANCE = 24


@dataclass(eq=False)
class DroppedTteok:
    x: float
    y: float
    color: str
    eater: object = None


class TteokSupply:
    def __init__(self):
        self.remaining = 3
        self.dropped = []

    def use(self, actor):
        if self.remaining == 0:
            return False
        color = ('white', 'green', 'pink')[3 - self.remaining]
        self.dropped.append(DroppedTteok(actor.x, actor.y, color))
        self.remaining -= 1
        return True

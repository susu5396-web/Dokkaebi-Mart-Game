"""한 판의 바람떡 수량과 바닥 배치. 유인 행동은 후속 작업이다."""
from dataclasses import dataclass


@dataclass(frozen=True)
class DroppedTteok:
    x: float
    y: float
    color: str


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

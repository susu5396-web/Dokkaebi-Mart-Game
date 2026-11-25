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
    """미니게임 보상으로 정해지는 퇴치 횟수. 명중했을 때만 소모한다."""
    def __init__(self, count=1):
        if type(count) is not int or not 1 <= count <= 5:
            raise ValueError('바람떡 초기 수량은 1~5개여야 합니다.')
        self.remaining = count

    def spend(self):
        if self.remaining == 0:
            return False
        self.remaining -= 1
        return True

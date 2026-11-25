"""시작 전 네 번의 바늘 맞추기. 기본 1개와 성공 수만큼 퇴치 횟수를 받는다."""
ATTEMPTS = 4
FEEDBACK_SECONDS = .65


class Preparation:
    def __init__(self):
        self.results = []
        self.phase = .08
        self.feedback = 0.0
        self.space_down = False

    @property
    def successes(self):
        return sum(self.results)

    @property
    def reward(self):
        return 1 + self.successes

    @property
    def done(self):
        return len(self.results) == ATTEMPTS

    @property
    def speed(self):
        return .65 + .22 * self.successes

    @property
    def zone_width(self):
        return .32 * .80 ** self.successes

    @property
    def position(self):
        return self.phase if self.phase <= 1 else 2 - self.phase

    def update(self, dt):
        if self.feedback > 0:
            self.feedback = max(0, self.feedback - max(0, dt))
            if self.feedback == 0 and not self.done:
                self.phase = .08
            return
        if not self.done:
            self.phase = (self.phase + max(0, dt) * self.speed) % 2

    def stop(self):
        if self.done or self.feedback > 0:
            return False
        self.results.append(abs(self.position - .5) <= self.zone_width / 2 + 1e-9)
        self.feedback = FEEDBACK_SECONDS
        return True

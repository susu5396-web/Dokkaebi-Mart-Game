"""시작 전 네 번의 바늘 맞추기. 기본 1개와 성공 수만큼 퇴치 횟수를 받는다."""
ATTEMPTS = 4
FEEDBACK_SECONDS = .65


class Preparation:
    def __init__(self):
        self.results = []
        self.phase = .08
        self.feedback = 0.0
        self.space_down = False
        self.stopped_width = self.zone_width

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
        self.stopped_width = self.zone_width
        self.results.append(abs(self.position - .5) <= self.zone_width / 2 + 1e-9)
        self.feedback = FEEDBACK_SECONDS
        return True

    def handle(self, event):
        import pico2d as p
        if event.type == p.SDL_WINDOWEVENT and event.window.event == p.SDL_WINDOWEVENT_FOCUS_LOST:
            self.space_down = False
        elif event.type == p.SDL_KEYUP and event.key.keysym.sym == p.SDLK_SPACE:
            self.space_down = False
        elif event.type == p.SDL_KEYDOWN:
            key = event.key.keysym.sym
            if key == p.SDLK_SPACE:
                if not event.key.repeat and not self.space_down:
                    self.stop()
                self.space_down = True
            elif not event.key.repeat:
                if key == p.SDLK_ESCAPE:
                    return 'lobby'
                if key in (p.SDLK_RETURN, p.SDLK_KP_ENTER) and self.done and self.feedback == 0:
                    return 'stage'
        return None

    def draw(self, art, stage):
        from market_art import box, SCREEN_W, SCREEN_H
        center = SCREEN_W / 2
        box((0, 0, SCREEN_W, SCREEN_H), (227, 237, 225))
        box((190, 120, SCREEN_W - 380, 700), (104, 143, 165))
        box((196, 126, SCREEN_W - 392, 688), (255, 249, 231))
        art.text(f'STAGE {stage} / 시작 전 미니게임', center, 174, 25, center=True)
        art.text('도깨비 잡을 준비!', center, 235, 48, center=True)
        art.text('초록 구간에 바늘이 들어오면 Space!', center, 300, 28, center=True)
        art.text('기본 1개 + 성공당 1개 / 총 4번 도전', center, 345, 24, center=True)
        left, top, width = 300, 430, SCREEN_W - 600
        zone = self.stopped_width if self.feedback > 0 else self.zone_width
        box((left - 5, top - 5, width + 10, 72), (62, 86, 108))
        box((left, top, width, 62), (211, 218, 217))
        box((left + width * (.5 - zone / 2), top, width * zone, 62), (90, 184, 119))
        needle = left + width * self.position
        box((needle - 4, top - 18, 8, 98), (205, 64, 50))
        for index in range(ATTEMPTS):
            x = center - 180 + index * 120
            result = self.results[index] if index < len(self.results) else None
            color = (88, 166, 112) if result is True else (197, 106, 92) if result is False else (180, 190, 194)
            box((x - 43, 552, 86, 43), color)
            art.text('성공' if result is True else '실패' if result is False else str(index + 1),
                     x, 574, 23, (255, 255, 255), True)
        art.text(f'바람떡 {self.reward}개 확보 / 최대 5개', center, 643, 32, center=True)
        if self.done:
            note = 'Enter: 이 수량으로 마트 입장' if self.feedback == 0 else '마지막 결과를 확인하세요'
        elif self.feedback > 0:
            note = '성공! 다음 도전은 더 빠르고 좁아집니다.' if self.results[-1] else '괜찮아요! 다음 기회를 노려보세요.'
        else:
            note = f'{len(self.results) + 1} / 4회 도전 중 / Space: 바늘 멈추기'
        art.text(note, center, 704, 26, center=True)
        art.text('본 게임 Space: 가까운 도깨비 1마리 퇴치 / 성공 시 바람떡 1개 소모',
                 center, 759, 22, center=True)
        art.text('Esc: 로비로 돌아가기', center, 862, 23, center=True)

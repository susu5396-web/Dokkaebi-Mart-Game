"""시작 전 다섯 번의 바람떡 바늘 맞추기."""
import ctypes
import random

ATTEMPTS = 5
FEEDBACK_SECONDS = .65
IMAGE_W, IMAGE_H = 1550, 1015
PIVOT_X, PIVOT_Y = 765, 663
DOT_X = (614, 694, 774, 854, 934)
DOT_Y = 805
TARGET_CENTERS = tuple(.25 + index * .05 for index in range(11))
TARGET_WIDTH = .24


class Preparation:
    def __init__(self):
        self.results = []
        self.phase = .29
        self.feedback = 0.0
        self.space_down = False
        self.target_index = random.randrange(len(TARGET_CENTERS))

    @property
    def successes(self):
        return sum(self.results)

    @property
    def reward(self):
        return min(5, 1 + self.successes)

    @property
    def done(self):
        return len(self.results) == ATTEMPTS

    @property
    def speed(self):
        # 실패해도 다음 시도는 빨라진다.
        return .65 + .20 * len(self.results)

    @property
    def zone_width(self):
        return TARGET_WIDTH - .03 * self.attempt_index

    @property
    def attempt_index(self):
        # Show the just-played target unchanged during result feedback.
        return min(ATTEMPTS - 1, max(0, len(self.results) - (self.feedback > 0)))

    @property
    def target_center(self):
        return TARGET_CENTERS[self.target_index]

    @property
    def position(self):
        return self.phase if self.phase <= 1 else 2 - self.phase

    def update(self, dt):
        if self.feedback > 0:
            self.feedback = max(0, self.feedback - max(0, dt))
            if self.feedback == 0:
                if self.done:
                    return 'stage'
                self.phase = .29
                choices = [index for index in range(len(TARGET_CENTERS))
                           if index != self.target_index]
                self.target_index = random.choice(choices)
            return None
        if not self.done:
            self.phase = (self.phase + max(0, dt) * self.speed) % 2
        return None

    def stop(self):
        if self.done or self.feedback > 0:
            return False
        self.results.append(abs(self.position - self.target_center) <= self.zone_width / 2 + 1e-9)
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
            elif not event.key.repeat and key == p.SDLK_ESCAPE:
                return 'lobby'
        return None

    def draw(self, art, stage):
        import pico2d as p
        from market_art import SCREEN_W, SCREEN_H, renderer

        sx, sy = SCREEN_W / IMAGE_W, SCREEN_H / IMAGE_H
        art.draw('week4/topview/ui/preparation_background',
                 (0, 0, SCREEN_W, SCREEN_H), fit=False)
        target_file = (f'preparation_target_{self.target_index:02d}' if self.attempt_index == 0
                       else f'preparation_target_{self.attempt_index}_{self.target_index:02d}')
        art.draw(f'week4/topview/ui/{target_file}',
                 (320 * sx, 215 * sy, 910 * sx, 300 * sy), fit=False)

        needle = art.image('week4/topview/ui/preparation_needle')
        dst = p.SDL_Rect(round((PIVOT_X - 50) * sx), round((PIVOT_Y - 410) * sy),
                         round(100 * sx), round(430 * sy))
        center = p.SDL_Point(round(50 * sx), round(410 * sy))
        angle = (self.position - .5) * 180
        p.SDL_RenderCopyEx(renderer(), needle.texture, None, ctypes.byref(dst),
                           angle, ctypes.byref(center), p.SDL_FLIP_NONE)
        art.draw('week4/topview/ui/preparation_pivot',
                 (713 * sx, 611 * sy, 104 * sx, 104 * sy), fit=False)

        for index, success in enumerate(self.results):
            x = DOT_X[index]
            if success:
                art.draw('week4/topview/ui/preparation_success_dot',
                         ((x - 24) * sx, (DOT_Y - 24) * sy, 48 * sx, 48 * sy), fit=False)
            else:
                art.text('X', x * sx, DOT_Y * sy, 39, (165, 57, 42), center=True)

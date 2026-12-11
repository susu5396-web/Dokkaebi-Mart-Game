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
        return self.successes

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

        prefix = 'week4/topview/ui/preparation_v2_'
        art.draw(prefix + 'background', (0, 0, SCREEN_W, SCREEN_H), fit=False)
        art.draw(prefix + 'banner', (339, 4, 790, 215), fit=False)
        title = art.image(prefix + 'title')
        art.draw(prefix + 'title', (734 - title.w / 2, 113 - title.h / 2,
                                   title.w, title.h), fit=False)
        art.draw(prefix + 'gauge', (284, 233, 900, 442), fit=False)
        art.draw(prefix + 'arc', (0, 0, SCREEN_W, SCREEN_H), fit=False)
        target = art.image(prefix + f'target_{self.attempt_index}')
        target_dst = p.SDL_Rect(0, 0, SCREEN_W, SCREEN_H)
        target_center = p.SDL_Point(734, 625)
        target_angle = (self.target_center - .5) * 180
        p.SDL_RenderCopyEx(renderer(), target.texture, None, ctypes.byref(target_dst),
                           target_angle, ctypes.byref(target_center), p.SDL_FLIP_NONE)

        needle = art.image(prefix + 'needle')
        dst = p.SDL_Rect(724, 625 - needle.h, needle.w, needle.h)
        center = p.SDL_Point(needle.w // 2, needle.h)
        angle = (self.position - .5) * 180
        p.SDL_RenderCopyEx(renderer(), needle.texture, None, ctypes.byref(dst),
                           angle, ctypes.byref(center), p.SDL_FLIP_NONE)
        art.draw(prefix + 'pivot', (696, 586, 76, 78), fit=False)

        for index, success in enumerate(self.results):
            x = 554 + 90 * index
            result_name = 'result_success' if success else 'result_failure'
            art.draw(prefix + result_name, (x - 36, 678, 72, 73), fit=False)
        for index in range(len(self.results), ATTEMPTS):
            x = 554 + 90 * index
            art.draw(prefix + 'result', (x - 36, 678, 72, 73), fit=False)
        art.draw(prefix + 'button', (424, 773, 620, 114), fit=False)
        space = art.image(prefix + 'space')
        art.draw(prefix + 'space', (734 - space.w / 2, 830 - space.h / 2,
                                   space.w, space.h), fit=False)

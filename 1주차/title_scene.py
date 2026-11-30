"""Layered title art and restrained idle motion."""
from math import radians, sin

from settings import HEIGHT, START_ASSET_DIR, BUTTON_WIDTH, BUTTON_HEIGHT, BUTTON_X, BUTTON_Y
from ui import load_ui_image


class TitleScene:
    def __init__(self):
        self.background = load_ui_image(START_ASSET_DIR / 'start-scene-bg.png')
        self.logo = load_ui_image(START_ASSET_DIR / 'start-title.png')
        self.hero = load_ui_image(START_ASSET_DIR / 'start-hero.png')
        self.dokkaebi = load_ui_image(START_ASSET_DIR / 'start-dokkaebi.png')
        self.button = load_ui_image(START_ASSET_DIR / 'start-button-wood.png')
        self.time = 0.0

    def update(self, dt):
        self.time += min(dt, 0.05)

    def draw_bouncing_dokkaebi(self, x, y, width, height, phase):
        bounce = abs(sin(self.time * 3.8 + phase))
        landing = 1 - bounce
        self.dokkaebi.rotate_draw(
            radians(2.5) * sin(self.time * 3.8 + phase),
            x, y + 15 * bounce,
            round(width * (1 + 0.045 * landing)),
            round(height * (1 - 0.06 * landing)),
        )

    def draw(self, window_w, window_h, menu_x, menu_y, hover_scale):
        # Pico2D keeps the original 600-pixel coordinate height after resizing.
        self.background.draw(window_w / 2, HEIGHT - window_h / 2, window_w, window_h)

        t = self.time
        self.logo.rotate_draw(radians(1.15) * sin(t * 2.0),
                              284, 455, 520, 160)
        self.draw_bouncing_dokkaebi(225, 294, 123, 112, 0.0)
        self.draw_bouncing_dokkaebi(351, 232, 153, 139, 1.3)
        sway = sin(t * 3.2)
        self.hero.rotate_draw(radians(2.5) * sway,
                              624 + 10 * sway, 290, 435, 420)

        self.button.draw(BUTTON_X + menu_x, BUTTON_Y - menu_y,
                         round(BUTTON_WIDTH * hover_scale),
                         round(BUTTON_HEIGHT * hover_scale))

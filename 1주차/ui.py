"""공통 그리기 함수와 닉네임 입력 UI."""
import ctypes
import math
import os
from pathlib import Path
from time import perf_counter

import pico2d
from settings import WIDTH, HEIGHT, FONT_PATH
from ui_theme import paper, rounded, tape, PAPER, MINT, TEAL, BORDER, BACKGROUND

NAVY = (25, 48, 88)
BLUE = (66, 115, 180)
MUTED = (105, 118, 138)
FIELD = (210, 305, 380, 80)
CONFIRM = (305, 55, 190, 85)
BACK = (16, 12, 120, 72)


def load_ui_image(path):
    """고해상도 UI를 축소할 때 픽셀 경계가 튀지 않도록 선형 보간한다."""
    image = pico2d.load_image(str(path))
    pico2d.SDL_SetTextureScaleMode(image.texture, pico2d.SDL_ScaleModeLinear)
    return image


def inside(x, y, rect):
    left, bottom, width, height = rect
    return left <= x <= left + width and bottom <= y <= bottom + height


def rounded_box(rect, color, radius=14):
    # SDL draws from the top left; UI coordinates use pico2d's bottom left.
    renderer = pico2d.open_canvas.__globals__["renderer"]
    left, bottom, width, height = map(int, rect)
    pico2d.SDL_SetRenderDrawColor(renderer, *color, 255)
    for row in range(height):
        edge = max(radius - row - 0.5, row - (height - radius) + 0.5, 0)
        inset = int(radius - math.sqrt(max(0, radius * radius - edge * edge)))
        y = HEIGHT - 1 - bottom - row
        pico2d.SDL_RenderDrawLine(renderer, left + inset, y, left + width - inset - 1, y)


def text_width(font, text):
    width, height = ctypes.c_int(), ctypes.c_int()
    pico2d.TTF_SizeUTF8(font.font, text.encode("utf-8"), ctypes.byref(width), ctypes.byref(height))
    return width.value


def centered(font, text, y, color=NAVY):
    font.draw((WIDTH - text_width(font, text)) / 2, y, text, color)


class NicknameUI:
    def __init__(self):
        font_dir = Path(os.environ.get("WINDIR", "C:/Windows")) / "Fonts"
        self.title_font = pico2d.load_font(str(FONT_PATH), 42)
        self.font = pico2d.load_font(str(FONT_PATH), 27)
        self.small = pico2d.load_font(str(FONT_PATH), 17)
        self.confirm_font = pico2d.load_font(str(FONT_PATH), 26)
        self.heading_font = pico2d.load_font(str(FONT_PATH), 29)
        self.hint_font = pico2d.load_font(str(FONT_PATH), 20)
        self.value = ""
        self.composition = ""
        self.error = ""
        self.saved_name = ""
        self.focused = False
        root = Path(__file__).resolve().parents[1]
        start = root / '1주차' / 'start assets'
        menu = root / 'assets' / 'menu'
        self.background = load_ui_image(start / 'start-scene-bg-market.png')
        self.ground_shadow = load_ui_image(start / 'start-ground-shadow.png')
        self.sign = load_ui_image(start / 'start-title-plaque.png')
        self.logo = load_ui_image(start / 'start-title.png')
        self.body = load_ui_image(menu / 'nickname_wagon_body_blank.png')
        self.wheel = load_ui_image(menu / 'nickname_wheel.png')
        self.confirm_button = load_ui_image(menu / 'nickname_confirm_blank.png')
        self.back_button = load_ui_image(menu / 'nickname_back_blank.png')
        self.confirm_scale = 1.0
        self.back_scale = 1.0
        self.arrival = 0.0

    def enter(self):
        self.arrival = 0.0

    def update(self, dt, mouse=(-1, -1)):
        self.arrival = min(1.0, self.arrival + min(dt, 0.05) / 1.35)
        easing = min(1.0, dt * 16)
        self.confirm_scale += ((1.06 if inside(*mouse, CONFIRM) else 1.0) - self.confirm_scale) * easing
        self.back_scale += ((1.06 if inside(*mouse, BACK) else 1.0) - self.back_scale) * easing

    def focus(self, enabled):
        self.focused = enabled
        self.composition = ""
        if enabled:
            pico2d.SDL_StartTextInput()
            width, height = ctypes.c_int(), ctypes.c_int()
            pico2d.SDL_GetWindowSize(pico2d.open_canvas.__globals__['window'], ctypes.byref(width), ctypes.byref(height))
            rect = pico2d.SDL_Rect(round(FIELD[0] * width.value / WIDTH),
                                  round((HEIGHT - FIELD[1] - FIELD[3]) * height.value / HEIGHT),
                                  round(FIELD[2] * width.value / WIDTH),
                                  round(FIELD[3] * height.value / HEIGHT))
            pico2d.SDL_SetTextInputRect(ctypes.byref(rect))
        else:
            pico2d.SDL_StopTextInput()

    def append(self, text):
        available = 12 - len(self.value)
        self.value += text[:available]
        self.composition = ""
        self.error = "닉네임은 최대 12자까지 입력할 수 있어요." if len(text) > available else ""

    def submit(self):
        if self.composition:
            return
        name = self.value.strip()
        if not name:
            self.error = "닉네임을 입력해 주세요."
            self.focus(True)
            return
        self.value = self.saved_name = name
        self.error = ""
        self.focus(False)

    def draw(self, x, y):
        self.background.draw(475, HEIGHT - 622 / 2, 950, 622)
        self.ground_shadow.draw(475, HEIGHT - 622 / 2, 950, 622)
        self.sign.draw(145, 505, 255, 130)
        self.logo.draw(145, 498, 290, 90)
        t = self.arrival
        travel = 1 - (1 - t) ** 3
        wagon_x = 1140 - 665 * travel
        wheel_angle = -(1140 - wagon_x) / 47
        self.body.draw(wagon_x, 345, 650, 390)
        for offset in (-190, 190):
            self.wheel.rotate_draw(wheel_angle, wagon_x + offset, 188, 94, 94)
        self.confirm_button.draw(475, 95, round(220 * self.confirm_scale), round(75 * self.confirm_scale))
        self.back_button.draw(90, 48, round(145 * self.back_scale), round(66 * self.back_scale))
        heading = '어떻게 불러드릴까요?'
        hint = '최대 12자'
        self.heading_font.draw(wagon_x - text_width(self.heading_font, heading) / 2,
                               427, heading, (255, 240, 204))
        self.hint_font.draw(wagon_x - text_width(self.hint_font, hint) / 2,
                            272, hint, (255, 240, 204))
        dark = (65, 38, 25)
        confirm_label = '확인'
        self.confirm_font.draw(475 - text_width(self.confirm_font, confirm_label) / 2,
                               95, confirm_label, dark)
        back_label = '뒤로'
        self.hint_font.draw(90 - text_width(self.hint_font, back_label) / 2,
                            48, back_label, (21, 77, 73))
        display = self.value + self.composition
        start_x = wagon_x - text_width(self.font, display) / 2
        self.font.draw(start_x, 336, display, (45, 36, 26))
        end_x = start_x + text_width(self.font, display)
        if self.composition:
            composition_x = start_x + text_width(self.font, self.value)
            rounded_box((composition_x, 327, max(2, end_x - composition_x), 2), (38, 92, 95), 0)
        if self.focused and perf_counter() % 1 < .5:
            rounded_box((end_x + 3, 333, 2, 28), (38, 92, 95), 0)
        if self.error:
            self.small.draw(475 - text_width(self.small, self.error) / 2, 149,
                            self.error, (255, 235, 210))

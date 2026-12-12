"""개별 PNG를 조합하는 로비와 스테이지·엔딩 미리보기 화면."""
import json
from math import sin
from pathlib import Path
import pico2d

from settings import (
    WIDTH, HEIGHT, LOBBY_ASSET_DIR, LOBBY_BACKGROUND, LOBBY_PANEL,
    LOBBY_STAGE, LOBBY_LOCKED, LOBBY_ACCOUNT, LOBBY_MUTED, FONT_PATH,
)
from grading import format_grade, rank_key
from ui import NAVY, BLUE, inside, rounded_box as base_rounded_box, text_width, load_ui_image


# Draw at native window resolution while retaining layout coordinates.
SCALE_X, SCALE_Y = 950 / WIDTH, 622 / HEIGHT


def screen_rect(rect):
    x, y, w, h = rect
    return x * SCALE_X, HEIGHT - 622 + y * SCALE_Y, w * SCALE_X, h * SCALE_Y


def rounded_box(rect, color, radius=14):
    base_rounded_box(screen_rect(rect), color, radius)


STAGE_ONE = (135, 164, 139, 220)
STAGE_TWO = (286, 164, 135, 220)
PLAY = (270, 35, 260, 72)
HEADER_MARKET = (16, 493, 548, 103)
ACCOUNT_PANEL = (576, 498, 208, 94)
LOGOUT = (660, 538, 58, 33)
QUIT = (722, 538, 49, 33)
PREVIEW = (594, 60, 176, 26)
RETURN = (270, 142, 260, 48)
RANK_TABS = {1: (500, 373, 87, 28), 2: (587, 373, 88, 28)}
RANK_PREVIOUS = (501, 185, 30, 25)
RANK_NEXT = (664, 185, 30, 25)
RANK_PAGE_SIZE = 4

CREAM = (255, 251, 237)
BORDER = (145, 165, 132)
TEAL = (65, 113, 104)
SHADOW = (211, 220, 204)
GOLD = (248, 205, 111)


def panel(rect, fill=CREAM, border=BORDER, radius=14, shadow=True):
    x, y, w, h = rect
    if shadow:
        rounded_box((x, y - 4, w, h), SHADOW, radius)
    rounded_box(rect, border, radius)
    rounded_box((x + 2, y + 2, w - 4, h - 4), fill, max(0, radius - 2))


class LobbyUI:
    def __init__(self, session, development_mode=False):
        self.session = session
        self.development_mode = development_mode
        self.message = ""
        self.ranking_stage = 1
        self.ranking_page = 0
        self.time = 0.0
        self.play_scale = 1.0
        self.images = {}
        self.bounds = json.loads((LOBBY_ASSET_DIR / "bounds.json").read_text(encoding="utf-8"))
        for name in self.bounds:
            self.images[name] = load_ui_image(LOBBY_ASSET_DIR / (name + ".png"))
        self.fonts = {
            size: pico2d.load_font(str(FONT_PATH), size)
            for size in range(12, 37)
        }
        menu_dir = Path(__file__).resolve().parents[1] / 'assets' / 'menu'
        self.menu_art = {
            'empty': load_ui_image(menu_dir / 'lobby_stage1.png'),
            'rows': load_ui_image(menu_dir / 'lobby_rank_rows.png'),
            'unlocked_empty': load_ui_image(menu_dir / 'lobby_stage2_unlocked.png'),
            'unlocked_rows': load_ui_image(menu_dir / 'lobby_stage2_unlocked_rows.png'),
            'selected_empty': load_ui_image(menu_dir / 'lobby_stage2_selected.png'),
            'selected_rows': load_ui_image(menu_dir / 'lobby_stage2_selected_rows.png'),
        }

    def art(self, name, rect, stretch=False, silhouette=False, tint=None):
        rect = screen_rect(rect)
        image = self.images[name]
        left, top, right, bottom = self.bounds[name]
        sw, sh = right - left, bottom - top
        x, y, width, height = rect
        palette = {
            "panel_flat": LOBBY_PANEL,
            "stage_card_flat": LOBBY_STAGE,
            "stage_locked_flat": LOBBY_LOCKED,
        }
        color = (0, 0, 0) if silhouette else tint or palette.get(name, (255, 255, 255))
        pico2d.SDL_SetTextureColorMod(image.texture, *color)
        if silhouette:
            image.opacify(0.23)
        try:
            if stretch and name == "panel_flat":
                # 9분할로 넓고 얇은 패널에서도 테두리 두께를 유지한다.
                source_x = (left, left + 32, right - 32, right)
                source_y = (top, top + 32, bottom - 32, bottom)
                target_x = (x, x + 12, x + width - 12, x + width)
                target_y = (y + height, y + height - 12, y + 12, y)
                for row in range(3):
                    for column in range(3):
                        cw = source_x[column + 1] - source_x[column]
                        ch = source_y[row + 1] - source_y[row]
                        dw = target_x[column + 1] - target_x[column]
                        dh = target_y[row] - target_y[row + 1]
                        image.clip_draw(source_x[column], image.h - source_y[row + 1], cw, ch,
                                        target_x[column] + dw / 2, target_y[row + 1] + dh / 2,
                                        round(dw), round(dh))
                return
            if not stretch:
                ratio = min(width / sw, height / sh)
                width, height = sw * ratio, sh * ratio
            image.clip_draw(left, image.h - bottom, sw, sh,
                            x + rect[2] / 2, y + rect[3] / 2, round(width), round(height))
        finally:
            # 공유 텍스처의 색과 투명도가 다음 에셋에 남지 않도록 복구한다.
            pico2d.SDL_SetTextureColorMod(image.texture, 255, 255, 255)
            image.opacify(1.0)

    def text(self, text, x, y, size=16, color=NAVY, center=False, max_width=None):
        x, y = x * SCALE_X, HEIGHT - 622 + y * SCALE_Y
        size = min(36, round(size * 1.22))
        max_width = max_width * SCALE_X if max_width else None
        font = self.fonts[size]
        if max_width:
            for candidate in sorted((s for s in self.fonts if s <= size), reverse=True):
                font = self.fonts[candidate]
                if text_width(font, text) <= max_width:
                    break
        if center:
            x -= text_width(font, text) / 2
        font.draw(x, y, text, color)

    def button(self, rect, label, mouse, primary=False, enabled=True, size=16):
        x, y, w, h = rect
        hovered = enabled and inside(*mouse, rect)
        fill = (62, 132, 139) if primary else (243, 248, 241)
        if not enabled:
            fill = (226, 231, 221)
        elif hovered:
            fill = (44, 111, 119) if primary else (225, 239, 229)
        panel(rect, fill, TEAL if primary and enabled else BORDER, radius=12)
        if primary and enabled:
            rounded_box((x + 15, y + h - 5, w - 30, 1), (133, 182, 177), 0)
        color = (255, 255, 245) if primary and enabled else NAVY if enabled else LOBBY_MUTED
        self.text(label, x + w / 2, y + h / 2 + 1, size, color, center=True)

    def click(self, x, y):
        for stage, rect in RANK_TABS.items():
            if inside(x, y, rect):
                self.ranking_stage = stage
                self.ranking_page = 0
                return None
        page_count = max(1, (len(self.session.records.ranking(self.ranking_stage)) + RANK_PAGE_SIZE - 1) // RANK_PAGE_SIZE)
        if inside(x, y, RANK_PREVIOUS):
            self.ranking_page = max(0, self.ranking_page - 1)
            return None
        if inside(x, y, RANK_NEXT):
            self.ranking_page = min(page_count - 1, self.ranking_page + 1)
            return None
        if inside(x, y, QUIT):
            return "quit"
        if inside(x, y, LOGOUT):
            self.session.reset()
            self.ranking_stage = 1
            self.ranking_page = 0
            self.message = ""
            return "title"
        if inside(x, y, STAGE_TWO):
            if not self.session.choose_stage(2):
                self.message = "1단계를 완료하면 선택할 수 있습니다."
            else:
                self.message = "2단계를 선택했습니다."
        elif inside(x, y, STAGE_ONE):
            self.session.choose_stage(1)
            self.message = "1단계가 선택됐어요. 준비완료를 눌러 주세요."
        elif inside(x, y, PLAY):
            if self.session.selected_stage is None:
                self.message = "먼저 플레이할 스테이지를 선택해 주세요."
            elif self.session.selected_stage == 2 and not self.session.stage2_unlocked:
                self.message = "1단계를 완료하면 선택할 수 있습니다."
            else:
                return "preparation"
        elif self.development_mode and inside(x, y, PREVIEW):
            return "ending"
        return None

    def draw(self, mouse):
        self.draw_concept(mouse)

    def update(self, dt, mouse):
        self.time += min(dt, 0.05)
        target = 1.08 if inside(*mouse, PLAY) else 1.0
        self.play_scale += (target - self.play_scale) * min(1.0, dt * 16)

    def draw_play_button(self):
        image = self.menu_art['empty']
        scale = 950 / image.w
        # The original caption is baked into every lobby illustration. Redraw the
        # plaque from the source art and fill its centre with a clean vertical strip.
        source_x, source_top, source_w, source_h = 505, 831, 540, 128
        center_y = HEIGHT - 622 + (image.h - source_top - source_h / 2) * scale
        image.clip_draw(source_x, image.h - source_top - source_h, source_w, source_h,
                        475, center_y, round(source_w * scale * self.play_scale),
                        round(source_h * scale * self.play_scale))
        image.clip_draw(650, image.h - 931, 8, 76,
                        475, center_y, round(258 * scale * self.play_scale),
                        round(76 * scale * self.play_scale))
        self.text('준비완료', 400, 57, round(30 * self.play_scale),
                  (21, 68, 65), center=True)

    def draw_ambient_motion(self):
        image = self.menu_art['empty']
        scale = 950 / image.w
        for x, top, width, height, phase in ((124, 120, 344, 186, 0),
                                              (1275, 130, 187, 181, 1.8)):
            sway = sin(self.time * 1.35 + phase) * 2.0
            image.clip_draw(x, image.h - top - height, width, height,
                            (x + width / 2) * scale + sway,
                            HEIGHT - 622 + (image.h - top - height / 2) * scale,
                            round(width * scale), round(height * scale))
        # A slight warm pulse at each lantern keeps the scene alive without a flash.
        pulse = 0.07 + 0.045 * sin(self.time * 4.1) + 0.025 * sin(self.time * 6.7)
        image.opacify(max(0.02, pulse))
        try:
            for x, top, width, height in ((35, 68, 112, 232), (1465, 65, 83, 232)):
                image.clip_draw(x, image.h - top - height, width, height,
                                (x + width / 2) * scale,
                                HEIGHT - 622 + (image.h - top - height / 2) * scale,
                                round(width * scale), round(height * scale))
        finally:
            image.opacify(1.0)

    def draw_concept(self, mouse):
        rows = self.session.records.ranking(self.ranking_stage)
        state = ('selected_' if self.session.selected_stage == 2 else
                 'unlocked_' if self.session.stage2_unlocked else '')
        self.menu_art[state + ('rows' if rows else 'empty')].draw(475, HEIGHT - 622 / 2, 950, 622)
        self.draw_ambient_motion()
        self.draw_play_button()
        if self.ranking_stage == 2:
            # The alternate tab is live even though the illustration is the shared base.
            rounded_box((502, 374, 84, 25), (246, 232, 203), 8)
            rounded_box((590, 374, 83, 25), (159, 195, 181), 8)
            self.text('1단계', 544, 386, 14, (65, 49, 40), center=True)
            self.text('2단계', 631, 386, 14, (20, 62, 67), center=True)
        if rows:
            start = self.ranking_page * RANK_PAGE_SIZE
            for index, (name, result) in enumerate(rows[start:start + RANK_PAGE_SIZE], start):
                y = 321 - (index - start) * 37
                rank = next(i + 1 for i, row in enumerate(rows) if rank_key(row[1]) == rank_key(result))
                self.text(str(rank), 496, y, 14, (47, 43, 37), center=True)
                self.text(name, 567, y, 14, (47, 43, 37), center=True, max_width=94)
                self.text(format_grade(result), 650, y, 14, (47, 43, 37), center=True, max_width=105)
            best = self.session.records.best(self.ranking_stage, self.session.nickname)
            self.text(format_grade(best) if best is not None else '미완료',
                      638, 169, 10, (49, 42, 37), center=True, max_width=59)
            pages = max(1, (len(rows) + RANK_PAGE_SIZE - 1) // RANK_PAGE_SIZE)
            if pages > 1:
                self.text('<', 516, 198, 15, (40, 74, 73), center=True)
                self.text(f'{self.ranking_page + 1} / {pages}', 595, 198, 13,
                          (40, 74, 73), center=True)
                self.text('>', 679, 198, 15, (40, 74, 73), center=True)
        if self.message:
            self.text(self.message, 400, 115, 13, (108, 48, 39), center=True, max_width=650)
        if self.development_mode:
            self.button(PREVIEW, '엔딩 미리보기', mouse, size=13)

    def draw_preview(self, mouse, ending=False):
        rounded_box((0, 0, WIDTH, HEIGHT), LOBBY_BACKGROUND, 0)
        self.art("panel_flat", (105, 105, 590, 415), stretch=True)
        self.art("market_banner", (135, 336, 530, 116))
        if ending:
            self.text("완료 화면 미리보기 / 개발 전용", 400, 490, 16, BLUE, center=True)
            self.text("장보기 완료!", 400, 300, 28, center=True)
            self.text("더 정확하고 빠른 장보기로 높은 등급에 도전하세요.", 400, 257, 18, center=True)
            self.text("스테이지별 랭킹에서 내 기록을 확인할 수 있어요.", 400, 229, 18, center=True)
        else:
            self.text("스테이지 미리보기", 400, 490, 16, BLUE, center=True)
            self.text(f"{self.session.selected_stage}단계를 선택했습니다.", 400, 300, 28, center=True)
            self.text("장보기 기능은 개발 중입니다.", 400, 257, 18, center=True)
            self.text("미리보기에서는 보상과 스테이지 해금이 발생하지 않아요.",
                      400, 229, 14, LOBBY_MUTED, center=True)
        self.button(RETURN, "로비로 돌아가기", mouse, primary=True, size=18)
        self.button(QUIT, "종료", mouse, size=14)

    def preview_click(self, x, y, ending=False):
        if inside(x, y, QUIT):
            return "quit"
        if inside(x, y, RETURN):
            if not ending:
                self.session.return_to_lobby()
            self.message = ""
            return "lobby"
        return None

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


def native_hitbox(cx, cy, width, height):
    """950×622 화면의 버튼 위치를 게임 입력 좌표로 변환한다."""
    return ((cx - width / 2) * WIDTH / 950,
            (cy - height / 2) * HEIGHT / 622,
            width * WIDTH / 950, height * HEIGHT / 622)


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
        # Use the same rounded Korean face as the other game screens.
        self.art_fonts = self.fonts
        menu_dir = Path(__file__).resolve().parents[1] / 'assets' / 'menu'
        self.start_button = load_ui_image(menu_dir / 'nickname_back_blank.png')
        start_dir = Path(__file__).resolve().parent / 'start assets'
        self.wagon_background = load_ui_image(start_dir / 'start-scene-bg-market.png')
        self.wagon_lock = load_ui_image(LOBBY_ASSET_DIR / 'lock_icon.png')
        layer_dir = menu_dir / 'layers'
        self.layers = {
            name: load_ui_image(layer_dir / (name + '.png'))
            for name in ('background', 'banner', 'stage_unselected',
                         'stage_unselected_unlocked', 'stage_selected_1',
                         'stage_selected_1_unlocked',
                         'stage_selected_2', 'ranking', 'ready_button',
                         'logout', 'quit', 'dokkaebi_green', 'dokkaebi_grey',
                         'curtain_left', 'curtain_right', 'rank_empty_icon',
                         'lantern_glow', 'stage_accent_1', 'stage_accent_2',
                         'stage_unlocked_button')
        }
        self.wagon_layers = {
            name: load_ui_image(layer_dir / (name + '.png'))
            for name in ('wagon_stage_frame', 'wagon_stage_card',
                         'wagon_stage_selected', 'wagon_ranking')
        }
        self.logout_icon = load_ui_image(layer_dir / 'lobby_logout_icon.png')
        self.quit_icon = load_ui_image(layer_dir / 'lobby_quit_icon.png')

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
                self.message = ""
        elif inside(x, y, STAGE_ONE):
            self.session.choose_stage(1)
            self.message = ""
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
        target = 1.06 if inside(*mouse, PLAY) else 1.0
        self.play_scale += (target - self.play_scale) * min(1.0, dt * 16)

    def wagon_text(self, label, x, y, size=18, color=(76, 45, 27), max_width=None):
        font = self.fonts[size]
        if max_width:
            for candidate in range(size, 11, -1):
                font = self.fonts[candidate]
                if text_width(font, label) <= max_width:
                    break
        font.draw(x - text_width(font, label) / 2, y, label, color)

    def draw_wagon_lobby(self, mouse):
        self.wagon_background.draw(475, 289, 950, 622)

        # 카드·도깨비·선택 테두리는 각각 독립적으로 그려 상태 변화가 판 크기에 영향을 주지 않는다.
        card = self.wagon_layers['wagon_stage_card']
        for x in (207, 361):
            # Only the parchment interior is visible through the frame's own arches.
            card.clip_draw(105, 388, 695, 1040, x, 302, 134, 244)
        if self.session.selected_stage in (1, 2):
            selected_x = 207 if self.session.selected_stage == 1 else 361
            self.wagon_layers['wagon_stage_selected'].draw(selected_x, 302, 149, 258)
        self.wagon_layers['wagon_stage_frame'].draw(282, 310, 430, 430)
        self.layers['dokkaebi_green'].draw(207, 320, 124, 113)
        for x in (337, 385):
            name = 'dokkaebi_green' if self.session.stage2_unlocked else 'dokkaebi_grey'
            self.layers[name].draw(x, 320, 66, 62)
        if not self.session.stage2_unlocked:
            self.wagon_lock.draw(361, 266, 42, 46)
        self.wagon_text('1단계', 207, 213, 20)
        self.wagon_text('2단계', 361, 213, 20)

        self.wagon_layers['wagon_ranking'].draw(683, 310, 340, 442)
        for stage, x in ((1, 633), (2, 734)):
            if stage == self.ranking_stage:
                self.layers['logout'].draw(x, 431, 99, 38)
            self.wagon_text(f'{stage}단계', x, 424, 17)
        rows = self.session.records.ranking(self.ranking_stage)
        start = self.ranking_page * RANK_PAGE_SIZE
        for index, (name, result) in enumerate(rows[start:start + RANK_PAGE_SIZE]):
            y = 393 - index * 29
            self.wagon_text(name, 653, y, 15, max_width=130)
            self.wagon_text(format_grade(result), 761, y, 13, max_width=75)
        if not rows:
            self.wagon_text('아직 완료 기록이 없어요', 683, 292, 17)
        pages = max(1, (len(rows) + RANK_PAGE_SIZE - 1) // RANK_PAGE_SIZE)
        if pages > 1:
            self.wagon_text('<', 646, 112, 15)
            self.wagon_text(f'{self.ranking_page + 1}/{pages}', 683, 112, 14)
            self.wagon_text('>', 712, 112, 15)

        self.logout_icon.draw(850, 552, 52, 52)
        self.quit_icon.draw(912, 552, 52, 52)
        self.start_button.draw(475, 55, round(210 * self.play_scale),
                               round(56 * self.play_scale))
        self.wagon_text('게임시작', 475, 55, 27)
        if self.message:
            self.wagon_text(self.message, 475, 102, 17, (255, 243, 220), max_width=460)
        if self.development_mode:
            self.button(PREVIEW, '엔딩 미리보기', mouse, size=13)

    def draw_layer(self, name, box, scale=1.0):
        left, top, right, bottom = box
        self.layers[name].draw(
            (left + right) * 950 / 3100,
            600 - (top + bottom) * 622 / 2028,
            round((right - left) * 950 / 1550 * scale),
            round((bottom - top) * 622 / 1014 * scale),
        )

    def draw_selected_stage_card(self, stage):
        """Show the ornate selected card without replacing the fixed outer panel."""
        if stage == 1:
            # Crop the first arched card from the original selected artwork.
            self.layers['stage_selected_1'].clip_draw(
                55, 51, 295, 420, 404 * 950 / 1550, 263, 181, 257)
        else:
            self.layers['stage_selected_2'].clip_draw(
                580, 85, 560, 760, 698 * 950 / 1550, 259, 190, 254)

    def draw_flag(self, name, box):
        """Wave the fabric in narrow strips while keeping its left edge fixed."""
        left, top, right, bottom = box
        image = self.layers[name]
        segments = 28
        target_x = left * 950 / 1550
        target_y = 600 - (top + bottom) * 622 / 2028
        target_w = (right - left) * 950 / 1550
        target_h = (bottom - top) * 622 / 1014
        for index in range(segments):
            start = index / segments
            end = (index + 1) / segments
            middle = (start + end) / 2
            source_left = round(start * image.w)
            source_right = round(end * image.w)
            source_w = max(1, source_right - source_left)
            distance = 1 - middle if name == 'curtain_right' else middle
            wave = distance * distance
            horizontal = sin(self.time * 1.9 + distance * 4.5) * 5 * wave
            vertical = sin(self.time * 2.1 + distance * 5.2) * 4 * wave
            image.clip_draw(source_left, 0, source_w, image.h,
                            target_x + middle * target_w + horizontal,
                            target_y + vertical,
                            round(target_w / segments + 1), round(target_h))

    def source_text(self, label, x, y, size, color=NAVY, width=None):
        font = self.art_fonts[min(36, size)]
        max_width = width * 950 / 1550 if width else None
        if max_width:
            for candidate in sorted((s for s in self.art_fonts if s <= size), reverse=True):
                font = self.art_fonts[candidate]
                if text_width(font, label) <= max_width:
                    break
        screen_x = x * 950 / 1550
        font.draw(screen_x - text_width(font, label) / 2,
                  600 - y * 622 / 1014, label, color)

    def draw_concept(self, mouse):
        rows = self.session.records.ranking(self.ranking_stage)
        self.draw_layer('background', (0, 0, 1550, 1014))
        glow = self.layers['lantern_glow']
        glow.opacify(0.08 + 0.035 * sin(self.time * 4.3)
                     + 0.018 * sin(self.time * 6.9))
        self.draw_layer('lantern_glow', (-25, 80, 180, 310))
        self.draw_layer('lantern_glow', (1380, 75, 1585, 305))
        glow.opacify(1.0)
        self.draw_flag('curtain_left', (95, 95, 370, 300))
        self.draw_flag('curtain_right', (1250, 130, 1475, 330))
        self.draw_layer('banner', (455, 132, 1080, 230))
        stage_box = (195, 229, 870, 810)
        self.draw_layer('stage_unselected', stage_box)
        if self.session.stage2_unlocked:
            self.draw_layer('stage_unlocked_button', stage_box)
        if self.session.selected_stage is not None:
            self.draw_selected_stage_card(self.session.selected_stage)
        self.draw_layer('ranking', (875, 228, 1390, 812))
        self.draw_layer('dokkaebi_green', (295, 400, 510, 595))
        if self.session.stage2_unlocked:
            self.draw_layer('dokkaebi_green', (570, 438, 694, 550))
            self.draw_layer('dokkaebi_green', (702, 438, 826, 550))
        else:
            self.draw_layer('dokkaebi_grey', (568, 430, 698, 555))
            self.draw_layer('dokkaebi_grey', (698, 430, 828, 555))
        self.draw_layer('ready_button', (505, 820, 1045, 968), self.play_scale)
        self.draw_layer('logout', (1265, 38, 1395, 122))
        self.draw_layer('quit', (1388, 38, 1504, 122))
        dark = (34, 77, 72)
        brown = (89, 54, 35)
        cream = (255, 242, 211)
        # All stage variants share one outer box. Text follows the plaque centres.
        # Centres measured from the blank plaques in stage_unselected.png.
        stage_header_x = 542
        stage_header_y = 277
        card_y, item_y, choice_y = 375, 650, 708
        first_card_x, second_card_x = 404, 698
        self.source_text('오늘의 장보기 준비', 768, 177, 18, dark)
        self.source_text('스테이지 선택', stage_header_x, stage_header_y + 7, 20, dark)
        self.source_text('장보기 성공 순위', 1148, 284, 19, dark)
        self.source_text('1단계', first_card_x, card_y + 2, 16, dark)
        self.source_text('2단계', second_card_x, card_y + 2, 16, cream)
        self.source_text('도깨비 1마리', first_card_x, item_y + 2, 15, brown)
        self.source_text('도깨비 2마리', second_card_x, item_y + 2, 15, brown)
        self.source_text('선택됨' if self.session.selected_stage == 1 else '선택 가능',
                         first_card_x, choice_y + 2, 14, dark)
        self.source_text('선택됨' if self.session.selected_stage == 2 else
                         '선택 가능' if self.session.stage2_unlocked else '1단계 완료 후 해금',
                         second_card_x, choice_y + 2, 13, dark if self.session.stage2_unlocked else cream,
                         width=205)
        if self.ranking_stage == 2:
            rounded_box((502, 374, 84, 25), (246, 232, 203), 8)
            rounded_box((590, 374, 83, 25), (159, 195, 181), 8)
        self.source_text('1단계', 1055, 360, 18, dark)
        self.source_text('2단계', 1225, 360, 18, brown)
        rank_column_x, name_column_x, score_column_x = 962, 1090, 1260
        self.source_text('순위', rank_column_x, 415, 15, (255, 243, 220))
        self.source_text('닉네임', name_column_x, 415, 15, (255, 243, 220))
        self.source_text('등급 / 점수', score_column_x, 415, 15, (255, 243, 220))
        if not rows:
            icon = self.layers['rank_empty_icon']
            icon.opacify(0.35)
            self.draw_layer('rank_empty_icon', (1020, 464, 1240, 610))
            icon.opacify(1.0)
            self.source_text('아직 완료 기록이 없어요', 1131, 619, 17, brown)
        self.source_text('내 최고 기록', 1030, 716, 15, dark)
        best = self.session.records.best(self.ranking_stage, self.session.nickname)
        self.source_text(format_grade(best) if best is not None else '미완료',
                         1237, 716, 12, brown, width=145)
        self.source_text('준비완료', 775, 890, round(30 * self.play_scale), dark)
        # The two PNGs have unequal transparent padding; use their visible centres.
        self.source_text('로그아웃', 1336, 88, 13, dark)
        self.source_text('종료', 1442, 88, 13, dark)
        if rows:
            start = self.ranking_page * RANK_PAGE_SIZE
            for index, (name, result) in enumerate(rows[start:start + RANK_PAGE_SIZE], start):
                y = 475 + (index - start) * 60
                rank = next(i + 1 for i, row in enumerate(rows) if rank_key(row[1]) == rank_key(result))
                self.source_text(str(rank), rank_column_x, y, 15, brown)
                self.source_text(name, name_column_x, y, 15, brown, width=160)
                self.source_text(format_grade(result), score_column_x, y, 15, brown, width=150)
            pages = max(1, (len(rows) + RANK_PAGE_SIZE - 1) // RANK_PAGE_SIZE)
            if pages > 1:
                self.source_text('<', 1000, 680, 15, dark)
                self.source_text(f'{self.ranking_page + 1} / {pages}', 1150, 680, 13, dark)
                self.source_text('>', 1310, 680, 15, dark)
        if self.message:
            self.source_text(self.message, 775, 811, 16, (255, 248, 220), width=920)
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

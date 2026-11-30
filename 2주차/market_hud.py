"""요구 목록은 표시 전용이며 카트 슬롯만 버리기를 처리한다."""
from ui_theme import paper, rounded, MINT, TEAL, BORDER, BACKGROUND
from catalog import CATEGORIES, PRODUCTS
from market_art import box, VIEW_W, SCREEN_W, SCREEN_H
from market_world import SHELVES, WORLD_W, WORLD_H, contains, CART_DEPOT

MAP_RECT = (VIEW_W + 12, 12, 396, 280)
LIST_RECT = (VIEW_W + 12, 322, 396, 280)
CART_RECT = (VIEW_W + 12, 610, 396, 338)
TOP_MAP_RECT = (VIEW_W + 80, 113, 260, 105)
TOP_LIST_RECT = (VIEW_W + 33, 307, 354, 283)
TOP_CART_RECT = (VIEW_W + 27, 692, 366, 205)


def cart_cell(index):
    x, y, w, h = CART_RECT
    col, row = index % 3, index // 3
    return x + 16 + col * 123, y + 94 + row * 108, 118, 102


def timer_color(seconds):
    return (205, 45, 46) if seconds < 60 else (40, 61, 83)


class MarketHUD:
    def __init__(self):
        self.offset = 0

    def slots(self, state):
        ids = list(state.inventory)
        self.offset = max(0, min(self.offset, max(0, ((len(ids) - 1) // 3 - 1) * 3)))
        result = []
        for index, pid in enumerate(ids[self.offset:self.offset + 6]):
            result.append((cart_cell(index), pid))
        return result

    def click(self, x, y, state):
        for rect, pid in self.slots(state):
            if contains(rect, x, y):
                state.discard(pid)
                return True
        return False

    def scroll(self, amount, x, y, state):
        if contains(CART_RECT, x, y):
            self.offset = max(0, self.offset - amount * 3)
            self.slots(state)

    def top_slots(self, state):
        ids = list(state.inventory)
        self.offset = max(0, min(self.offset, max(0, ((len(ids) - 1) // 4 - 1) * 4)))
        return [((TOP_CART_RECT[0] + index % 4 * 91,
                  TOP_CART_RECT[1] + index // 4 * 101, 84, 92), pid)
                for index, pid in enumerate(ids[self.offset:self.offset + 8])]

    def top_click(self, x, y, state):
        for rect, pid in self.top_slots(state):
            if contains(rect, x, y):
                state.discard(pid)
                return True
        return False

    def top_scroll(self, amount, x, y, state):
        if contains(TOP_CART_RECT, x, y):
            self.offset = max(0, self.offset - amount * 4)
            self.top_slots(state)

    def draw_top(self, art, state, actor, dokkaebi, tteok, preparation_results=()):
        """Compose separate transparent decorations with crisp live game information."""
        ink, wood, cream = (49, 34, 25), (110, 66, 34), (255, 246, 222)
        green = (47, 91, 59)
        box((VIEW_W, 0, SCREEN_W - VIEW_W, SCREEN_H), (243, 221, 181))
        # Draw the green frame over the shared rail so its edge reaches the viewport boundary.
        art.draw('week4/topview/ui/connected_sidebar_blank',
                 (VIEW_W - 25, 0, SCREEN_W - VIEW_W + 25, SCREEN_H),
                 trim=True, fit=False)
        art.draw('week4/topview/ui/market_green_border',
                 (0, 0, VIEW_W, SCREEN_H), fit=False)
        # 기존 시계와 바람떡 이미지를 중앙의 한 장식 안에 모은다.
        sign_x = (VIEW_W - 810) / 2
        sign_y = 26
        art.draw('week4/topview/ui/status_sign_no_rope',
                 (sign_x, sign_y, 810, 88), trim=True, fit=False)

        art.draw('week4/topview/ui/status_clock_clear', (sign_x + 37, sign_y + 18, 50, 50), trim=True)
        minutes, seconds = divmod(max(0, int(state.remaining)), 60)
        art.text(f'{minutes:02d}:{seconds:02d}', sign_x + 155, sign_y + 46, 29,
                 (175, 45, 39) if state.remaining < 60 else ink, center=True)
        rounded((sign_x + 221, sign_y + 28, 255, 36), wood, 18)
        rounded((sign_x + 225, sign_y + 32, 247, 28), (52, 43, 27), 14)
        fill = round(239 * max(0, min(1, state.remaining / state.time_limit)))
        if fill:
            rounded((sign_x + 229, sign_y + 36, fill, 20),
                    (177, 60, 44) if state.remaining < 60 else (130, 195, 48), 10)
        colors = ('white', 'green', 'pink', 'white', 'green')
        # 준비 게임의 다섯 결과를 각각 표시한다. 기본 지급 1개는 숫자로 함께 안내한다.
        earned = list(preparation_results) if preparation_results else [True]
        spent = max(0, 1 + sum(preparation_results) - tteok) if preparation_results else 1 - min(1, tteok)
        for index in range(5):
            x = sign_x + 520 + index * 48
            if index < len(earned) and earned[index] and index >= spent:
                art.draw('week4/topview/items/baram_tteok_' + colors[index],
                         (x, sign_y + 24, 37, 40), trim=True)
            elif index < len(earned) and not earned[index]:
                art.text('X', x + 18, sign_y + 44, 30, (175, 54, 42), center=True)
            else:
                rounded((x + 4, sign_y + 27, 30, 34), (189, 166, 126), 13)
        if preparation_results:
            art.text(f'{tteok}개', sign_x + 766, sign_y + 77, 16, cream, center=True)

        def parchment(rect):
            x, y, w, h = rect
            rounded((x, y, w, h), (173, 105, 43), 15)
            rounded((x + 4, y + 4, w - 8, h - 8), (255, 237, 195), 12)
            rounded((x + 10, y + 10, w - 20, h - 20), (255, 246, 220), 9)
            for px, py in ((x + 18, y + 18), (x + w - 18, y + 18),
                           (x + 18, y + h - 18), (x + w - 18, y + h - 18)):
                rounded((px - 3, py - 3, 6, 6), (219, 157, 81), 3)

        def title(label, y):
            rounded((VIEW_W + 105, y, 210, 45), (152, 87, 33), 19)
            rounded((VIEW_W + 109, y + 4, 202, 37), (255, 246, 220), 16)
            art.text(label, VIEW_W + 210, y + 23, 30, ink, center=True)

        parchment((VIEW_W + 10, 17, 400, 219))
        title('지도', 28)
        mx, my, mw, mh = TOP_MAP_RECT
        rounded((mx - 12, my - 15, mw + 24, mh + 30), (166, 108, 53), 10)
        rounded((mx - 8, my - 11, mw + 16, mh + 22), (255, 241, 207), 8)
        for sx, sy, sw, sh in SHELVES:
            rx, ry = mx + sx / WORLD_W * mw, my + sy / WORLD_H * mh
            rw, rh = max(9, sw / WORLD_W * mw), sh / WORLD_H * mh
            rounded((rx, ry, rw, rh), wood, 3)
            rounded((rx + 2, ry + 2, max(3, rw - 4), max(3, rh - 4)),
                    (187, 145, 99), 2)
        px, py = mx + actor.x / WORLD_W * mw, my + actor.y / WORLD_H * mh
        rounded((px - 5, py - 5, 10, 10), (40, 105, 215), 3)
        for enemy in dokkaebi:
            if enemy.phase == 'active':
                gx, gy = mx + enemy.x / WORLD_W * mw, my + enemy.y / WORLD_H * mh
                rounded((gx - 4, gy - 4, 8, 8), (173, 70, 141), 2)

        parchment((VIEW_W + 10, 246, 400, 378))
        title('장보기 목록', 257)
        lx, ly, lw, lh = TOP_LIST_RECT
        rows = list(state.required.items())
        row_h = lh / max(5, len(rows))
        for index, (pid, count) in enumerate(rows):
            product = PRODUCTS[pid]
            cy = ly + (index + .5) * row_h
            complete = state.inventory.get(pid, 0) >= count
            rounded((lx, cy - 12, 24, 24), wood, 5)
            rounded((lx + 3, cy - 9, 18, 18), cream, 3)
            if complete:
                art.text('✓', lx + 12, cy, 22, green, center=True)
            art.draw('week4/topview/list_icons/' + product.icon,
                     (lx + 37, cy - 20, 40, 40), trim=True)
            art.lines(product.name, lx + 188, cy, 195, 23, ink)
            art.text(f'{state.inventory.get(pid, 0)}/{count}',
                     lx + lw - 22, cy, 23, green if complete else ink, center=True)
            if index < len(rows) - 1:
                box((lx, ly + (index + 1) * row_h - 1, lw, 1), (219, 171, 106))

        parchment((VIEW_W + 10, 633, 400, 310))
        title('인벤토리', 644)
        for index in range(8):
            sx = TOP_CART_RECT[0] + index % 4 * 91
            sy = TOP_CART_RECT[1] + index // 4 * 101
            rounded((sx, sy, 84, 92), (164, 105, 53), 13)
            rounded((sx + 3, sy + 3, 78, 86), (255, 243, 211), 11)
            art.text('✿', sx + 42, sy + 46, 18, (239, 198, 137), center=True)
        for (sx, sy, sw, sh), pid in self.top_slots(state):
            product = PRODUCTS[pid]
            art.draw('week4/topview/list_icons/' + product.icon,
                     (sx + 15, sy + 10, 54, 54), trim=True)
            art.text(f'x{state.inventory[pid]}', sx + 61, sy + 74,
                     18, ink, center=True)
        rounded((VIEW_W + 342, 654, 61, 35), green, 14)
        art.text(f'{len(state.inventory)}/8', VIEW_W + 372, 672, 20,
                 (255, 246, 220), center=True)


    def draw(self, art, state, actor, dokkaebi=()):
        box((VIEW_W, 0, 420, SCREEN_H), BACKGROUND)
        paper((16, 22, 364, 100))
        art.text('남은 시간', 47, 49, 20, color=TEAL)
        art.text(f'{int(state.remaining)} 초', 232, 80, 39, color=timer_color(state.remaining), center=True)
        # 지도에는 매대 카테고리와 플레이어만 표시한다.
        paper(MAP_RECT, header=True, decorated=True)
        art.text('마트 지도', VIEW_W + 230, 47, 30, center=True)
        mx, my, mw, mh = VIEW_W + 30, 90, 358, 154
        for i, (sx, sy, sw, sh) in enumerate(SHELVES):
            rx, ry = mx + sx / WORLD_W * mw, my + sy / WORLD_H * mh
            rw, rh = sw / WORLD_W * mw, sh / WORLD_H * mh
            rx -= rw * .125
            ry -= rh * .125
            rw, rh = rw * 1.25, rh * 1.25
            box((rx, ry, rw, rh), (126, 157, 141))
            box((rx + 3, ry + 3, rw - 6, rh - 6), (188, 208, 183))
            art.text(CATEGORIES[i], rx + rw / 2, 83, 21, center=True)
            for divider in range(1, 4):
                box((rx + 3, ry + rh * divider / 4, rw - 6, 2), (155, 180, 157))
        px, py = mx + actor.x / WORLD_W * mw, my + actor.y / WORLD_H * mh
        box((px - 7.5, py - 7.5, 15, 15), (255, 255, 255))
        box((px - 5, py - 5, 10, 10), (30, 100, 221))
        for enemy in dokkaebi:
            if enemy.phase != 'active':
                continue
            gx, gy = mx + enemy.x / WORLD_W * mw, my + enemy.y / WORLD_H * mh
            color = (210, 54, 45) if enemy.stolen_pid is not None else (126, 67, 170)
            box((gx - 7, gy - 7, 14, 14), (255, 255, 255))
            box((gx - 5, gy - 5, 10, 10), color)
        art.text('파랑: 플레이어  보라: 도깨비  빨강: 상품 도난',
                 VIEW_W + 210, 249, 16, center=True)
        paper(LIST_RECT, header=True, decorated=True)
        art.text('장보기 목록', VIEW_W + 230, 318, 31, center=True)
        x, y, w, h = LIST_RECT
        for index, (pid, count) in enumerate(state.required.items()):
            product = PRODUCTS[pid]
            cy = y + 95 + index * 47
            art.draw('icons/' + product.icon, (x + 14, cy - 26, 55, 53), trim=True)
            art.lines(product.name, x + 202, cy, 250, 26, regular=True)
            complete = state.inventory.get(pid, 0) >= count
            if complete:
                rounded((x + 6, cy - 20, 4, 39), TEAL, 2)
            art.text('완료' if complete else f'{count}개', x + 352, cy, 24,
                     color=TEAL if complete else (40, 61, 83), center=True)
            if index < len(state.required) - 1:
                box((x + 20, cy + 24, w - 40, 1), (215, 222, 201))
        paper(CART_RECT, header=True, decorated=True)
        art.text('카트 인벤토리', VIEW_W + 230, 648, 31, center=True)
        art.text('상품 클릭: 1개 버리기', VIEW_W + 210, 685, 21, center=True)
        for index in range(6):
            sx, sy, sw, sh = cart_cell(index)
            rounded((sx, sy, sw, sh), BORDER, 10)
            rounded((sx + 2, sy + 2, sw - 4, sh - 4), (255, 253, 244), 8)
        for (sx, sy, sw, sh), pid in self.slots(state):
            product = PRODUCTS[pid]
            art.draw('icons/' + product.icon, (sx + (sw - 85) / 2, sy - 7, 85, 73), trim=True)
            art.lines(product.name, sx + sw / 2, sy + 83, sw - 8, 21)
            box((sx + sw - 46, sy + 34, 43, 28), TEAL)
            art.text(f'x{state.inventory[pid]}', sx + sw - 25, sy + 48, 20, (255, 255, 255), True)
        if not state.inventory:
            art.text('카트가 비어 있습니다', VIEW_W + 210, 932, 21, center=True)
        if len(state.inventory) > 6:
            art.text('마우스 휠: 다른 상품 보기', VIEW_W + 210, 932, 21, center=True)


def draw_banish_supply(art, remaining):
    """기존 개별 떡 이미지를 조합해 0~5개를 표시한다."""
    paper((392, 22, 350, 90))
    art.text(f'바람떡 {remaining}개', 409, 44, 23, color=TEAL)
    rounded((573, 32, 151, 26), MINT, 7)
    art.text('Space 퇴치', 649, 45, 19, color=TEAL, center=True)
    colors = ('white', 'green', 'pink', 'white', 'green')
    for index in range(5):
        rect = (410 + index * 62, 66, 48, 32)
        if index < remaining:
            art.draw('week3/items/baram_tteok/baram_tteok_' + colors[index], rect, trim=True)

"""요구 목록은 표시 전용이며 카트 슬롯만 버리기를 처리한다."""
from ui_theme import paper, rounded, MINT, TEAL, BORDER, BACKGROUND
from catalog import CATEGORIES, PRODUCTS
from market_art import box, VIEW_W, SCREEN_W, SCREEN_H
from market_world import SHELVES, WORLD_W, WORLD_H, contains, CART_DEPOT

MAP_RECT = (VIEW_W + 12, 12, 396, 260)
LIST_RECT = (VIEW_W + 12, 280, 396, 322)
CART_RECT = (VIEW_W + 12, 610, 396, 338)
TOP_CART_RECT = (468, 871, 530, 78)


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
        self.offset = max(0, min(self.offset, max(0, len(ids) - 6)))
        return [((TOP_CART_RECT[0] + 68 + index * 75, TOP_CART_RECT[1] + 9, 67, 59), pid)
                for index, pid in enumerate(ids[self.offset:self.offset + 6])]

    def top_click(self, x, y, state):
        for rect, pid in self.top_slots(state):
            if contains(rect, x, y):
                state.discard(pid)
                return True
        return False

    def top_scroll(self, amount, x, y, state):
        if contains(TOP_CART_RECT, x, y):
            self.offset = max(0, self.offset - amount * 3)
            self.top_slots(state)

    def draw_top(self, art, state, actor, dokkaebi, tteok):
        """탑뷰 전용 HUD. 참조 시안의 위치를 게임 논리 해상도에 맞춘다."""
        cream, wood, ink, green = (255, 244, 218), (174, 125, 76), (75, 58, 42), (60, 91, 67)

        def panel(rect, fill=cream):
            x, y, w, h = rect
            rounded((x, y + 4, w, h), (101, 81, 58), 18)
            rounded(rect, wood, 18)
            rounded((x + 3, y + 3, w - 6, h - 6), fill, 15)

        panel((16, 17, 199, 70))
        art.text('◷', 55, 52, 34, ink, center=True)
        minutes, seconds = divmod(max(0, int(state.remaining)), 60)
        art.text(f'{minutes:02d}:{seconds:02d}', 132, 52, 32, timer_color(state.remaining), center=True)

        panel((226, 22, 303, 57), green)
        for index, color in enumerate(('white', 'green', 'pink', 'white')):
            art.draw('week3/items/baram_tteok/baram_tteok_' + color,
                     (242 + index * 52, 29, 45, 42), trim=True)
        art.text(f'×{tteok}', 489, 51, 28, cream, center=True)

        mx, my, mw, mh = 1191, 17, 257, 159
        panel((mx, my, mw, mh), green)
        ax, ay, aw, ah = mx + 25, my + 33, mw - 50, mh - 54
        for sx, sy, sw, sh in SHELVES:
            rx, ry = ax + sx / WORLD_W * aw, ay + sy / WORLD_H * ah
            rw, rh = max(9, sw / WORLD_W * aw), sh / WORLD_H * ah
            rounded((rx, ry, rw, rh), cream, 3)
            rounded((rx + 2, ry + 3, max(3, rw - 4), rh - 6), (142, 171, 131), 2)
        px, py = ax + actor.x / WORLD_W * aw, ay + actor.y / WORLD_H * ah
        rounded((px - 5, py - 5, 10, 10), (50, 126, 224), 3)
        for enemy in dokkaebi:
            if enemy.phase == 'active':
                gx, gy = ax + enemy.x / WORLD_W * aw, ay + enemy.y / WORLD_H * ah
                rounded((gx - 4, gy - 4, 8, 8), (198, 108, 166), 2)

        lx, ly, lw, lh = 1091, 224, 356, 417
        panel((lx, ly, lw, lh))
        rounded((lx + 20, ly + 14, lw - 40, 43), green, 14)
        done = sum(state.inventory.get(pid, 0) >= count for pid, count in state.required.items())
        art.text('장보기', lx + 42, ly + 36, 23, cream)
        art.text(f'{done}/{len(state.required)}', lx + lw - 49, ly + 36, 23, cream, center=True)
        for index, (pid, count) in enumerate(state.required.items()):
            product = PRODUCTS[pid]
            cy = ly + 91 + index * 63
            complete = state.inventory.get(pid, 0) >= count
            rounded((lx + 21, cy - 14, 25, 26), green if complete else (220, 194, 153), 6)
            if complete:
                art.text('✓', lx + 34, cy, 21, cream, center=True)
            else:
                rounded((lx + 24, cy - 11, 19, 20), cream, 4)
            art.draw('icons/' + product.icon, (lx + 53, cy - 25, 49, 48), trim=True)
            art.lines(product.name, lx + 196, cy, 180, 20, color=ink)
            art.text(f'{count}개', lx + lw - 31, cy, 19, ink, center=True)
            if index < len(state.required) - 1:
                box((lx + 25, cy + 29, lw - 50, 1), (223, 198, 158))

        panel(TOP_CART_RECT, green)
        art.text('▣', TOP_CART_RECT[0] + 35, TOP_CART_RECT[1] + 39, 29, cream, center=True)
        for index in range(6):
            sx, sy = TOP_CART_RECT[0] + 68 + index * 75, TOP_CART_RECT[1] + 9
            rounded((sx, sy, 67, 59), (222, 196, 153), 9)
            rounded((sx + 2, sy + 2, 63, 55), cream, 7)
        for (sx, sy, sw, sh), pid in self.top_slots(state):
            product = PRODUCTS[pid]
            art.draw('icons/' + product.icon, (sx + 10, sy + 2, 47, 43), trim=True)
            art.text(f'×{state.inventory[pid]}', sx + 49, sy + 48, 16, ink, center=True)

        rounded((16, SCREEN_H - 43, 380, 31), green, 10)
        art.text('WASD 이동   Shift 달리기   E 매대   Space 떡', 206,
                 SCREEN_H - 27, 17, cream, center=True)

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

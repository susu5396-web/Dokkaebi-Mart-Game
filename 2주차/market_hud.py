"""요구 목록은 표시 전용이며 카트 슬롯만 버리기를 처리한다."""
from ui_theme import paper, rounded, MINT, TEAL, BORDER, BACKGROUND
from catalog import CATEGORIES, PRODUCTS
from market_art import box, VIEW_W, SCREEN_H
from market_world import SHELVES, WORLD_W, WORLD_H, contains, CART_DEPOT

MAP_RECT = (VIEW_W + 12, 12, 396, 260)
LIST_RECT = (VIEW_W + 12, 280, 396, 322)
CART_RECT = (VIEW_W + 12, 610, 396, 338)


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
        depot_x, depot_y = mx + CART_DEPOT[0] / WORLD_W * mw, my + CART_DEPOT[1] / WORLD_H * mh
        box((depot_x - 5, depot_y - 5, 10, 10), (30, 150, 110))
        px, py = mx + actor.x / WORLD_W * mw, my + actor.y / WORLD_H * mh
        box((px - 7.5, py - 7.5, 15, 15), (255, 255, 255))
        box((px - 5, py - 5, 10, 10), (30, 100, 221))
        for enemy in dokkaebi:
            if enemy.phase != 'active':
                continue
            gx, gy = mx + enemy.x / WORLD_W * mw, my + enemy.y / WORLD_H * mh
            color = (210, 54, 45) if enemy.cart is not None else (126, 67, 170)
            box((gx - 7, gy - 7, 14, 14), (255, 255, 255))
            box((gx - 5, gy - 5, 10, 10), color)
        art.text('파랑: 플레이어  보라: 도깨비  빨강: 도난  초록: 보관소',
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
            art.text('R: 카트 회수 / 보관소' if state.cart is None else '카트가 비어 있습니다', VIEW_W + 210, 932, 21, center=True)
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

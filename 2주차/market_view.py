"""월드와 매대의 시각 표현. 입력과 수량 변경은 장면에서 처리한다."""
from types import SimpleNamespace
from ui_theme import paper, rounded, PAPER, MINT, TEAL, BACKGROUND
from catalog import CATEGORIES, PRODUCTS
from market_art import VIEW_W, VIEW_H, SCREEN_W, SCREEN_H, box, clip
from market_world import SHELVES, CHECKOUT, dokkaebi_dens, camera, CART_DEPOT, CHECKOUT_RANGE


def draw_world(art, actor, sprite, dokkaebi=(), dokkaebi_sprite=None, message="", stage=1, cart=None, cart_sprite=None, dropped_tteok=(), recoverable=None, loose_carts=()):
    cx, cy = camera(actor, VIEW_W, VIEW_H)
    clip((0, 0, VIEW_W, VIEW_H))
    tile = 400
    for y in range(int(cy // tile) * tile, int(cy + VIEW_H) + tile, tile):
        for x in range(int(cx // tile) * tile, int(cx + VIEW_W) + tile, tile):
            art.draw('environment/topview_floor', (x - cx, y - cy, tile, tile))
    for index, (dx, dy, dw, dh) in enumerate(dokkaebi_dens(stage)):
        art.draw("environment/dokkaebi_den", (dx - cx, dy - cy, dw, dh), trim=True)
        label_y = dy + dh + 20 if index == 0 else dy - 20
        label = f"도깨비 굴 {index + 1}" if stage == 2 else "도깨비 굴"
        art.text(label, dx + dw / 2 - cx, label_y - cy, 23, center=True)
    for category, (x, y, w, h) in enumerate(SHELVES):
        # 세 개의 긴 모듈을 연결해 이동 가능한 8구간 매대를 표현한다.
        for part in range(3):
            art.draw('environment/topview_shelf', (x - cx, y + part * h / 3 - cy, w, h / 3), trim=True, fit=False)
        for label_y in (y - 26, y + h + 28):
            paper((x - cx - 8, label_y - cy - 19, w + 16, 38))
            art.text(CATEGORIES[category], x + w / 2 - cx, label_y - cy, 24, center=True)
    x, y, w, h = CHECKOUT
    box((x - cx - CHECKOUT_RANGE, y - cy - CHECKOUT_RANGE,
         w + CHECKOUT_RANGE * 2, h + CHECKOUT_RANGE * 2), (242, 219, 148))
    art.text('주의: 계산대 접근 시 제출 후 종료', x + w / 2 - cx, y - cy - 85, 23, center=True)
    art.draw('environment/checkout', (x - cx, y - cy, w, h), trim=True)
    art.text('계산대 / 등급 평가', x + w / 2 - cx, y + h + 24 - cy, 23, center=True)
    if cart_sprite is not None:
        dx, dy = CART_DEPOT
        box((dx - cx - 65, dy - cy - 60, 130, 120), (207, 220, 219))
        for offset in (-22, 0, 22):
            cart_sprite.draw(SimpleNamespace(direction='up'), dx + offset - cx, dy - cy)
        art.text('카트 보관소 [R]', dx - cx, dy + 85 - cy, 23, center=True)
    for tteok in dropped_tteok:
        art.draw('week3/items/baram_tteok/baram_tteok_' + tteok.color,
                 (tteok.x - cx - 22, tteok.y - cy - 16, 44, 32), trim=True)
    actors = [(actor, sprite)] + [(enemy, dokkaebi_sprite) for enemy in dokkaebi]
    if cart is not None and cart_sprite is not None:
        actors.append((cart, cart_sprite))
    if cart_sprite is not None:
        actors.extend((loose, cart_sprite) for loose in loose_carts)
        actors.extend((enemy.cart, cart_sprite) for enemy in dokkaebi if enemy.cart is not None)
    for character, sheet in sorted(actors, key=lambda pair: pair[0].y):
        sheet.draw(character, character.x - cx, character.y - cy)
    for loose in loose_carts:
        art.text('남겨진 카트 / R 회수', loose.x - cx, loose.y - cy - 65, 21, center=True)
    for enemy in dokkaebi:
        if enemy.phase != 'active':
            continue
        label = ('R 회수 가능' if enemy is recoverable else
                 f'먹는 중 {enemy.eating_in:.1f}초' if enemy.behavior == 'eat' else
                 '바람떡으로 이동 중' if enemy.behavior == 'lure' else
                 '잠시 멈춤' if enemy.behavior == 'pause' else
                 '도난 카트' if enemy.cart is not None else '')
        if label:
            art.text(label, enemy.x - cx, enemy.y - cy - 82, 21, (180, 48, 39), center=True)
    if message:
        paper((40, 145, VIEW_W - 80, 50))
        art.text(message, VIEW_W / 2, 170, 25, center=True, max_width=VIEW_W - 110)
    nearby = actor.nearby()
    if nearby:
        paper(((VIEW_W - 500) / 2, VIEW_H - 66, 500, 42))
        art.text(f'E  {CATEGORIES[nearby[0]]} 매대 살펴보기', VIEW_W / 2, VIEW_H - 45, 23, center=True)
    clip()
    draw_controls(art)


def product_slots():
    spacing = (VIEW_W - 104) / 4
    return [(52 + index * spacing, 300, spacing - 8, 390) for index in range(4)]


def draw_shelf(art, state, category, section, message):
    clip((0, 0, VIEW_W, VIEW_H))
    art.draw('environment/shelfview_background', (0, 0, VIEW_W, VIEW_H), fit=False)
    art.draw('environment/shelfview_shelf', (20, 268, VIEW_W - 40, 455), fit=False)
    for index, (x, y, w, h) in enumerate(product_slots()):
        product = PRODUCTS[state.layout[category][section][index]]
        art.draw('icons/' + product.icon, (x + 12, y + 24, w - 24, 270), trim=True)
        paper((x, 622, w, 72))
        art.lines(product.name, x + w / 2, 656, w - 16, 27, bold=True)
    if message:
        art.text(message, VIEW_W / 2, 805, 22, (148, 98, 35), True, VIEW_W - 80)
    clip()
    draw_controls(art, shelf=True)


def draw_controls(art, shelf=False):
    box((0, VIEW_H, VIEW_W, 70), BACKGROUND)
    if shelf:
        items = [('W/S', '옆 칸'), ('클릭', '담기'), ('Space', '퇴치'), ('E / Esc', '탑뷰')]
        note = 'R 카트 회수 · 방향키로도 이동할 수 있어요'
    else:
        items = [('WASD', '이동'), ('Shift', '달리기'), ('E', '매대'), ('R', '카트')]
        note = 'Space 퇴치 · Esc 로비 · 계산대 접근 시 제출 후 종료'
    for index, (key, label) in enumerate(items):
        x = 20 + index * 245
        rounded((x, VIEW_H + 8, 105, 29), PAPER, 7)
        art.text(key, x + 52, VIEW_H + 23, 20, TEAL, center=True)
        art.text(label, x + 116, VIEW_H + 23, 20)
    art.text(note, VIEW_W / 2, VIEW_H + 55, 18, TEAL, center=True)

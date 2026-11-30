"""월드와 매대의 시각 표현. 입력과 수량 변경은 장면에서 처리한다."""
from ui_theme import paper, rounded, PAPER, MINT, TEAL, BACKGROUND
from catalog import CATEGORIES, PRODUCTS
from market_art import VIEW_W, VIEW_H, SCREEN_W, SCREEN_H, box, clip
from market_world import SHELVES, CHECKOUT, WORLD_W, WORLD_H, dokkaebi_dens

TOP_WORLD_H = 845
FENCE_OFFSET = 37
FENCE_HEIGHT = 115
FENCE_BOTTOM_MARGIN = 10
CATEGORY_SIGN_ICONS = ('milk', 'salt_bread', 'drink', 'ramen_packet', 'snack_bag')


def draw_category_sign(art, category, center_x, center_y):
    """크림색 바닥 표지판에 대표 상품과 상품군 이름을 함께 표시한다."""
    w, h = 248, 54
    x, y = center_x - w / 2, center_y - h / 2
    rounded((x, y + 4, w, h), (156, 104, 48), 27)
    rounded((x, y, w, h), (155, 91, 35), 27)
    rounded((x + 2, y + 2, w - 4, h - 4), (255, 215, 140), 25)
    rounded((x + 5, y + 5, w - 10, h - 10), (255, 242, 207), 22)
    # 양 끝의 작은 장식과 안쪽 테두리로 기존 매대의 따뜻한 색감을 잇는다.
    for dot_x in (x + 18, x + w - 21):
        rounded((dot_x, y + 12, 3, 3), (188, 123, 55), 1)
    label = CATEGORIES[category]
    icon_w, gap = 44, 12
    text_w = len(label) * 30
    start_x = center_x - (icon_w + gap + text_w) / 2
    art.draw('week4/topview/list_icons/' + CATEGORY_SIGN_ICONS[category],
             (start_x, y + 6, icon_w, h - 12), trim=True)
    art.text(label, start_x + icon_w + gap + text_w / 2, center_y, 32,
             (78, 43, 20), center=True)


def top_camera(actor):
    """탑뷰 UI 밖에 플레이어가 남도록 월드를 여유 있게 따라간다."""
    edge = 150
    fence_bottom = CHECKOUT[1] + CHECKOUT[3] + FENCE_OFFSET + FENCE_HEIGHT
    bottom_limit = fence_bottom + FENCE_BOTTOM_MARGIN - SCREEN_H
    return (max(-edge, min(WORLD_W - VIEW_W + edge, actor.x - VIEW_W / 2)),
            max(-edge, min(bottom_limit, actor.y - TOP_WORLD_H / 2)))


def draw_world(art, actor, sprite, dokkaebi=(), dokkaebi_sprite=None, message="", stage=1):
    # 아래 안내 영역까지 월드 좌표의 바닥을 이어 그린다.
    tile = 400
    cx, cy = top_camera(actor)
    clip((0, 0, VIEW_W, SCREEN_H))
    for y in range(int(cy // tile) * tile, int(cy + SCREEN_H) + tile, tile):
        for x in range(int(cx // tile) * tile, int(cx + VIEW_W) + tile, tile):
            art.draw('week4/topview/warm_checker_floor', (x - cx, y - cy, tile, tile))
    # Shelves and actors may continue below the former controls strip.
    clip((0, 0, VIEW_W, SCREEN_H))
    for index, (dx, dy, dw, dh) in enumerate(dokkaebi_dens(stage)):
        art.draw("week4/topview/dokkaebi_den", (dx - cx, dy - cy, dw, dh), trim=True)
        label_y = dy + dh + 20 if index == 0 else dy - 20
        label = f"도깨비 굴 {index + 1}" if stage == 2 else "도깨비 굴"
        art.text(label, dx + dw / 2 - cx, label_y - cy, 23, center=True)
    for category, (x, y, w, h) in enumerate(SHELVES):
        # 세 개의 긴 모듈을 연결해 이동 가능한 8구간 매대를 표현한다.
        for part in range(3):
            art.draw_shelf_sprite(category,
                     (x - cx, y + part * h / 3 - cy, w, h / 3))
        for label_y in (y - 38, y + h + 40):
            draw_category_sign(art, category, x + w / 2 - cx, label_y - cy)
    x, y, w, h = CHECKOUT
    art.draw('week4/topview/checkout_flower',
             (x - cx - w * .075, y - cy - h * .075, w * 1.15, h * 1.15),
             trim=True, fit=False)
    art.text('계산대', x + w / 2 - cx, y + h + 24 - cy, 20, (86, 62, 45), center=True)
    actors = [(actor, sprite)] + [(enemy, dokkaebi_sprite) for enemy in dokkaebi]
    for character, sheet in sorted(actors, key=lambda pair: pair[0].y):
        sheet.draw(character, character.x - cx, character.y - cy, topview=True)
    for enemy in dokkaebi:
        if enemy.phase != 'active':
            continue
        label = f'상품 도난 · {enemy.escape_in:.1f}초' if enemy.stolen_pid is not None else ''
        if label:
            art.text(label, enemy.x - cx, enemy.y - cy - 82, 21, (180, 48, 39), center=True)
    if message:
        box((SCREEN_W / 2 - 255, 182, 510, 48), (255, 250, 236))
        art.text(message, SCREEN_W / 2, 206, 24, (35, 43, 31), center=True, max_width=480)
    nearby = actor.nearby()
    if nearby:
        box((VIEW_W / 2 - 176, TOP_WORLD_H - 72, 352, 48), (255, 250, 236))
        box((VIEW_W / 2 - 166, TOP_WORLD_H - 63, 38, 30), (63, 77, 52))
        art.text('E', VIEW_W / 2 - 147, TOP_WORLD_H - 48, 22,
                 (255, 255, 255), center=True)
        art.text(CATEGORIES[nearby[0]], VIEW_W / 2 + 20,
                 TOP_WORLD_H - 48, 23, (35, 43, 31), center=True)
    clip()
    # 하단 울타리는 월드 장애물이 아닌 화면 테두리 장식이다.
    fence_y = CHECKOUT[1] + CHECKOUT[3] + FENCE_OFFSET
    art.draw('week4/topview/ui/flower_fence',
             (0, fence_y - cy, VIEW_W, FENCE_HEIGHT), trim=True, fit=False)


def product_slots():
    spacing = (VIEW_W - 104) / 4
    return [(52 + index * spacing, 300, spacing - 8, 390) for index in range(4)]


def draw_shelf(art, state, category, section, message):
    clip((0, 0, VIEW_W, SCREEN_H))
    art.draw('environment/shelfview_background', (0, 0, VIEW_W, SCREEN_H), fit=False)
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
    if shelf:
        rounded((174, 733, 699, 44), (143, 106, 68), 10)
        rounded((176, 735, 695, 40), (255, 246, 222), 8)
        art.text('W/S  옆 칸     클릭  담기     Space  퇴치     E/Esc  닫기',
                 VIEW_W / 2, 755, 20, (62, 79, 49), center=True)
        return
    top = VIEW_H
    box((0, top, VIEW_W, 70), BACKGROUND)
    items = [('WASD', '이동'), ('Shift', '달리기'), ('E', '매대'), ('Space', '퇴치')]
    note = 'Esc 로비 · 계산대 접근 시 상품 부족과 관계없이 결제'
    for index, (key, label) in enumerate(items):
        x = 20 + index * 245
        rounded((x, top + 8, 105, 29), PAPER, 7)
        art.text(key, x + 52, top + 23, 20, TEAL, center=True)
        art.text(label, x + 116, top + 23, 20)
    art.text(note, VIEW_W / 2, top + 55, 18, TEAL, center=True)

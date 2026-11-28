"""월드와 매대의 시각 표현. 입력과 수량 변경은 장면에서 처리한다."""
from ui_theme import paper, rounded, PAPER, MINT, TEAL, BACKGROUND
from catalog import CATEGORIES, PRODUCTS
from market_art import VIEW_W, VIEW_H, SCREEN_W, SCREEN_H, box, clip
from market_world import SHELVES, CHECKOUT, WORLD_W, WORLD_H, dokkaebi_dens, CHECKOUT_RANGE

TOP_WORLD_H = 845


def top_camera(actor):
    """탑뷰 UI 밖에 플레이어가 남도록 월드를 여유 있게 따라간다."""
    edge = 150
    return (max(-edge, min(WORLD_W - VIEW_W + edge, actor.x - VIEW_W / 2)),
            max(-edge, min(WORLD_H - TOP_WORLD_H + edge, actor.y - TOP_WORLD_H / 2)))


def draw_world(art, actor, sprite, dokkaebi=(), dokkaebi_sprite=None, message="", stage=1):
    # UI가 놓인 오른쪽과 아래쪽에는 월드 캐릭터를 그리지 않는다.
    # 바깥쪽에도 같은 바닥을 깔아 패널 뒤 배경이 끊기지 않게 한다.
    for y in range(0, SCREEN_H + 256, 256):
        for x in range(0, SCREEN_W + 256, 256):
            art.draw('week4/topview/floor_reference', (x, y, 256, 256))
    cx, cy = top_camera(actor)
    clip((0, 0, VIEW_W, TOP_WORLD_H))
    tile = 256
    for y in range(int(cy // tile) * tile, int(cy + TOP_WORLD_H) + tile, tile):
        for x in range(int(cx // tile) * tile, int(cx + VIEW_W) + tile, tile):
            art.draw('week4/topview/floor_reference', (x - cx, y - cy, tile, tile))
    # Decoration stays outside the playable bounds: no new obstacles or occlusion.
    for edge_x in (-150, 1100):
        art.draw_region('week4/topview/market_backdrop', (0, 0, 1536, 180),
                        (edge_x - cx, -180 - cy, 1250, 180))
        art.draw_region('week4/topview/market_backdrop', (0, 750, 1536, 274),
                        (edge_x - cx, WORLD_H - cy, 1250, 224))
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
        for label_y in (y - 26, y + h + 28):
            rounded((x - cx - 8, label_y - cy - 19, w + 16, 38), (143, 106, 68), 15)
            rounded((x - cx - 5, label_y - cy - 16, w + 10, 32), (255, 239, 204), 12)
            art.text(CATEGORIES[category], x + w / 2 - cx, label_y - cy, 21,
                     (86, 62, 45), center=True)
    x, y, w, h = CHECKOUT
    rounded((x - cx - CHECKOUT_RANGE, y - cy - CHECKOUT_RANGE,
             w + CHECKOUT_RANGE * 2, h + CHECKOUT_RANGE * 2), (235, 217, 168), 18)
    art.draw('week4/topview/checkout', (x - cx, y - cy, w, h), trim=True)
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
        rounded((SCREEN_W / 2 - 255, 182, 510, 48), (255, 242, 211), 16)
        art.text(message, SCREEN_W / 2, 206, 22, center=True, max_width=480)
    nearby = actor.nearby()
    if nearby:
        rounded((VIEW_W / 2 - 160, TOP_WORLD_H - 65, 320, 38), (255, 242, 211), 14)
        art.text(f'E  {CATEGORIES[nearby[0]]}', VIEW_W / 2, TOP_WORLD_H - 46, 21, center=True)
    clip()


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
        note = '상품을 훔친 도깨비를 Space로 잡으면 되찾을 수 있어요'
    else:
        items = [('WASD', '이동'), ('Shift', '달리기'), ('E', '매대'), ('Space', '퇴치')]
        note = 'Esc 로비 · 계산대 접근 시 상품 부족과 관계없이 결제'
    for index, (key, label) in enumerate(items):
        x = 20 + index * 245
        rounded((x, VIEW_H + 8, 105, 29), PAPER, 7)
        art.text(key, x + 52, VIEW_H + 23, 20, TEAL, center=True)
        art.text(label, x + 116, VIEW_H + 23, 20)
    art.text(note, VIEW_W / 2, VIEW_H + 55, 18, TEAL, center=True)

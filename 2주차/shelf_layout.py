"""Shared geometry for shelf art, product placement, labels, and clicks."""

VIEW_W = 1047
SHELF_RECT = (20, 268, VIEW_W - 40, 455)
SLOT_COUNT = 4
SLOT_MARGIN = 52
SLOT_GAP = 8


def product_slots():
    step = (VIEW_W - 2 * SLOT_MARGIN) / SLOT_COUNT
    return [(SLOT_MARGIN + SLOT_GAP / 2 + index * step,
             300, step - SLOT_GAP, 390)
            for index in range(SLOT_COUNT)]


def slot_centers():
    return tuple(x + w / 2 for x, _, w, _ in product_slots())


def divider_centers():
    centers = slot_centers()
    return tuple((left + right) / 2 for left, right in zip(centers, centers[1:]))

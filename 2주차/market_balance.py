"""개선안의 임시 이동 속도. 최소 속도는 기본 속도의 40%로 제한한다."""
BASE_SPEED = 300
NO_CART_MULTIPLIER = 1.40
ENEMY_MULTIPLIER = 1.15
STOLEN_CART_MULTIPLIER = .75
WEIGHT_PENALTY = .02
MIN_MULTIPLIER = .40
RUN_MULTIPLIER = 1.40
RECOVERY_RANGE = 200
RECOVERY_PROTECTION = 4.0
BANISH_PROTECTION = 1.0
THEFT_PAUSE = 1.0
RECOVERY_PAUSE = 1.5


def movement_speed(cart, enemy=False):
    if cart is None:
        return BASE_SPEED * (ENEMY_MULTIPLIER if enemy else NO_CART_MULTIPLIER)
    multiplier = STOLEN_CART_MULTIPLIER if enemy else 1.0
    return BASE_SPEED * max(MIN_MULTIPLIER, multiplier - WEIGHT_PENALTY * sum(cart.inventory.values()))

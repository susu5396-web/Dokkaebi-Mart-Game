"""장보기 장면의 입력 및 수명 관리."""
from math import hypot
import random
import pico2d as p
from catalog import PRODUCTS
from market_state import MarketState
from market_world import Actor, contains
from market_art import Art, VIEW_W
from market_player import PlayerSprite
from market_balance import BASE_SPEED, RUN_MULTIPLIER, BANISH_PROTECTION
from market_warning import ProximityWarning
from market_tteok import TteokSupply
from market_dokkaebi import (DokkaebiSprite, spawn_dokkaebi, movement_clear, clear_path,
    PLAYER_RADIUS, ENEMY_RADIUS, STEAL_RANGE, STOLEN_CART_LIMIT)
from market_hud import MarketHUD
from market_view import draw_world, draw_shelf, product_slots
from market_result import draw_result, RESULT_BUTTON
from session import Session

UP = (p.SDLK_w, p.SDLK_UP)
DOWN = (p.SDLK_s, p.SDLK_DOWN)
LEFT = (p.SDLK_a, p.SDLK_LEFT)
RIGHT = (p.SDLK_d, p.SDLK_RIGHT)


class Market:
    def __init__(self, session=None, play_sound=None):
        self.session = session if session is not None else Session()
        self.play_sound = play_sound or (lambda name: None)
        self.art, self.sprite = Art(), PlayerSprite()
        self.dokkaebi_sprite = DokkaebiSprite()
        self.reset()

    def reset(self, charges=1, preparation_results=()):
        self.state, self.actor, self.hud = MarketState(), Actor(), MarketHUD()
        self.state.cart.owner = self.actor
        self.state.cart.follow(self.actor)
        self.warning = ProximityWarning()
        self.tteok = TteokSupply(charges)
        self.preparation_results = tuple(preparation_results)
        self.keys = set()
        self.result_elapsed = 0.0
        self.shelf = None
        self.message, self.message_time = '', 0
        self.stage = self.session.selected_stage or 1
        self.dokkaebi = spawn_dokkaebi(self.stage)
        self.new_record = False
        self.theft_grace = 0
        self.checkout_inside = False
        self.differences = []
        self.inspection_time = 0

    @property
    def cart(self):
        return self.state.cart

    def preload(self):
        # 원본 PNG와 축소 텍스처를 첫 게임 입장 전에 캐시에 준비한다.
        self.draw()
        draw_shelf(self.art, self.state, 0, 0, '')
        width = product_slots()[0][2]
        for icon in {product.icon for product in PRODUCTS.values()}:
            for w, h in ((55, 53), (85, 73), (width - 24, 270)):
                self.art.draw('icons/' + icon, (0, 0, w, h), trim=True)

    def player_path_clear(self, start):
        return movement_clear(start, (self.actor.x, self.actor.y),
                              [(enemy, ENEMY_RADIUS) for enemy in self.dokkaebi], PLAYER_RADIUS)

    def align_player(self, category, section, side):
        old = self.actor.x, self.actor.y
        old_direction = self.actor.direction
        if not self.actor.align(category, section, side):
            return False
        if not self.player_path_clear(old):
            self.actor.x, self.actor.y = old
            self.actor.direction = old_direction
            return False
        if self.cart is not None:
            self.cart.reset(self.actor)
        return True

    def steal_item(self, enemy):
        if (not self.state.inventory or enemy.stolen_pid is not None or self.theft_grace > 0
                or enemy.phase != 'active' or enemy.behavior != 'chase'):
            return False
        pid = random.choice(list(self.state.inventory))
        self.state.discard(pid)
        enemy.stolen_pid = pid
        enemy.escape_in = STOLEN_CART_LIMIT
        enemy.path.clear()
        enemy.repath_in = 0
        self.theft_grace = 1.0
        self.message = PRODUCTS[pid].name + ' 1개 도난! 5초 안에 Space로 되찾으세요.'
        self.message_time = 3
        self.play_sound('theft')
        return True

    def repel(self):
        if self.state.outcome is not None:
            return
        self.message_time = 2
        if self.tteok.remaining == 0:
            self.message = '바람떡이 없습니다.'
            return
        candidates = [enemy for enemy in self.dokkaebi if enemy.phase == 'active'
                      and hypot(enemy.x - self.actor.x, enemy.y - self.actor.y) <= 220
                      and clear_path((self.actor.x, self.actor.y), (enemy.x, enemy.y))]
        if not candidates:
            self.message = '가까이에 퇴치할 도깨비가 없습니다. 바람떡은 유지됩니다.'
            return
        enemy = min(candidates, key=lambda e: hypot(e.x - self.actor.x, e.y - self.actor.y))
        recovered = enemy.stolen_pid
        if enemy.banish():
            # 입력은 update의 접촉·강탈 판정보다 먼저 처리한다.
            # 같은 프레임의 다른 도깨비도 카트를 빼앗지 못하게 보호한다.
            self.theft_grace = max(self.theft_grace, BANISH_PROTECTION)
            self.tteok.spend()
            if recovered is not None:
                self.state.add(recovered)
            self.message = f'도깨비 퇴치! 남은 횟수 {self.tteok.remaining}회'
            if recovered is not None:
                self.message += ' / ' + PRODUCTS[recovered].name + ' 1개 회수'
                self.play_sound('theft')
            self.warning.update(0, self.actor, self.dokkaebi)

    def inspect_cart(self):
        if self.shelf or not self.actor.at_checkout() or self.state.outcome is not None:
            return
        if self.cart is None:
            self.message, self.message_time = '계산하려면 카트가 필요합니다.', 2
            return
        self.differences = self.state.checkout()
        self.inspection_time = 6 if self.differences else 0
        if self.state.outcome == 'success':
            self.play_sound('win')
            self.session.complete_stage(self.stage)
            self.new_record = self.session.records.record(
                self.stage, self.session.nickname, self.state.result)
            self.keys.clear()
            self.actor.moving = False

    def result_destination(self):
        return 'lobby'

    def handle(self, event):
        if self.state.outcome is not None:
            if event.type == p.SDL_KEYDOWN and not event.key.repeat and event.key.keysym.sym in (
                    p.SDLK_RETURN, p.SDLK_KP_ENTER, p.SDLK_ESCAPE):
                return self.result_destination()
            if (event.type == p.SDL_MOUSEBUTTONDOWN and event.button.button == p.SDL_BUTTON_LEFT
                    and contains(RESULT_BUTTON, event.button.x, event.button.y)):
                self.play_sound('click')
                return self.result_destination()
            return None

        if event.type == p.SDL_WINDOWEVENT and event.window.event == p.SDL_WINDOWEVENT_FOCUS_LOST:
            self.keys.clear()
        elif event.type == p.SDL_KEYUP:
            self.keys.discard(event.key.keysym.sym)
        elif event.type == p.SDL_KEYDOWN:
            key = event.key.keysym.sym
            previous = set(self.keys)
            self.keys.add(key)
            if event.key.repeat:
                return None
            if key == p.SDLK_ESCAPE:
                if self.shelf:
                    self.shelf = None
                    self.keys.clear()
                else:
                    return 'lobby'
            elif key == p.SDLK_SPACE and key not in previous:
                self.repel()
            elif key == p.SDLK_e:
                if self.shelf:
                    self.shelf = None
                elif self.actor.at_checkout():
                    self.inspect_cart()
                else:
                    nearby = self.actor.nearby()
                    if nearby and self.align_player(*nearby):
                        self.shelf = nearby
                self.keys.clear()
                self.actor.moving = False
            elif self.shelf and key in (*UP, *DOWN):
                direction_keys = UP if key in UP else DOWN
                if any(k in previous for k in direction_keys):
                    return None
                category, section, side = self.shelf
                target = section + (-1 if key in UP else 1)
                if 0 <= target < 8 and self.align_player(category, target, side):
                    self.shelf = category, target, side
        elif event.type == p.SDL_MOUSEBUTTONDOWN and event.button.button == p.SDL_BUTTON_LEFT:
            x, y = event.button.x, event.button.y
            if x >= VIEW_W:
                self.hud.top_click(x, y, self.state)
            elif self.shelf:
                category, section, _ = self.shelf
                for index, rect in enumerate(product_slots()):
                    if contains(rect, x, y):
                        self.play_sound('click')
                        pid = self.state.layout[category][section][index]
                        self.state.add(pid)
                        self.message = (PRODUCTS[pid].name + ' 1개를 담았습니다.' if self.cart is not None
                                        else '상품을 담을 수 없습니다.')
                        self.message_time = 2
                        break
        elif event.type == p.SDL_MOUSEWHEEL:
            import ctypes
            x, y = ctypes.c_int(), ctypes.c_int()
            p.SDL_GetMouseState(ctypes.byref(x), ctypes.byref(y))
            from market_art import renderer
            lx, ly = ctypes.c_float(), ctypes.c_float()
            p.SDL_RenderWindowToLogical(renderer(), x.value, y.value, ctypes.byref(lx), ctypes.byref(ly))
            self.hud.top_scroll(event.wheel.y, lx.value, ly.value, self.state)
        return None

    def update(self, dt):
        previous_outcome = self.state.outcome
        self.state.update(dt)
        if previous_outcome is None and self.state.outcome == 'timeout':
            self.play_sound('timeout')
        if self.state.outcome is not None:
            self.result_elapsed += max(0, dt)
        dt = min(dt, 0.05)
        if self.state.outcome is not None:
            self.keys.clear()
            self.actor.moving = False
            for enemy in self.dokkaebi:
                enemy.moving = False
            return
        self.theft_grace = max(0, self.theft_grace - dt)
        self.inspection_time = max(0, self.inspection_time - dt)
        self.message_time -= dt
        if self.message_time <= 0:
            self.message = ''
        if not self.shelf:
            down = lambda keys: any(key in self.keys for key in keys)
            old = self.actor.x, self.actor.y
            running = down((p.SDLK_LSHIFT, p.SDLK_RSHIFT))
            self.actor.move(int(down(RIGHT)) - int(down(LEFT)),
                            int(down(DOWN)) - int(down(UP)), dt,
                            running, BASE_SPEED * (RUN_MULTIPLIER if running else 1))
            if not self.player_path_clear(old):
                self.actor.x, self.actor.y = old
                self.actor.moving = False
            if self.cart is not None:
                self.cart.follow(self.actor)
            inside = self.actor.at_checkout()
            if inside and not self.checkout_inside:
                self.inspect_cart()
            self.checkout_inside = inside
        if self.state.outcome is None:
            for enemy in self.dokkaebi:
                enemy.update(dt, self.actor, self.dokkaebi)
                if (hypot(enemy.x - self.actor.x, enemy.y - self.actor.y) <= STEAL_RANGE
                        and clear_path((enemy.x, enemy.y), (self.actor.x, self.actor.y))):
                    self.steal_item(enemy)

        self.warning.update(dt, self.actor, self.dokkaebi)

    def draw(self):
        if self.shelf:
            draw_shelf(self.art, self.state, *self.shelf[:2], self.message)
        else:
            draw_world(self.art, self.actor, self.sprite, self.dokkaebi, self.dokkaebi_sprite,
                       self.message, stage=self.stage)
        self.hud.draw_top(self.art, self.state, self.actor, self.dokkaebi,
                          self.tteok.remaining, self.preparation_results)
        if self.state.outcome is None and self.theft_grace > 0:
            self.art.text(f'도난 보호 {self.theft_grace:.1f}초', 392, 112, 22, (30, 130, 95))
        if self.state.outcome is None and self.warning.visible:
            self.art.draw('week3/ui/dokkaebi_warning', (VIEW_W - 260, 16, 240, 125), trim=True)
        draw_result(self.art, self)

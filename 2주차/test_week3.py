"""경고 경계와 카트 회전 경로의 회귀 검사."""
import unittest
from types import SimpleNamespace
from market_world import Actor, can_stand
from market_cart import Cart
from market_warning import ProximityWarning


class Week3Tests(unittest.TestCase):
    def test_warning_boundary_blink_and_inactive_enemies(self):
        actor = Actor(x=100, y=100)
        enemy = SimpleNamespace(x=401, y=100, phase='active')
        warning = ProximityWarning()
        warning.update(.1, actor, [enemy])
        self.assertFalse(warning.active)
        enemy.x = 400
        warning.update(.1, actor, [enemy])
        self.assertTrue(warning.visible)
        warning.update(.31, actor, [enemy])
        self.assertFalse(warning.visible)
        enemy.x = 449
        warning.update(.01, actor, [enemy])
        self.assertTrue(warning.active)
        enemy.x = 451
        warning.update(.01, actor, [enemy])
        self.assertFalse(warning.active)
        enemy.x, enemy.phase = 101, 'hidden'
        warning.update(.1, actor, [enemy])
        self.assertFalse(warning.active)
        active = SimpleNamespace(x=200, y=100, phase='active')
        warning.update(.1, actor, [enemy, active])
        self.assertTrue(warning.visible)

    def test_cart_is_in_front_even_when_turning_in_place(self):
        actor = Actor(x=500, y=1000)
        cart = Cart(actor)
        for direction, dx, dy in (('up', 0, -60), ('down', 0, 60), ('left', -60, 0), ('right', 60, 0)):
            actor.direction = direction
            cart.follow(actor)
            self.assertEqual((cart.x, cart.y), (actor.x + dx, actor.y + dy))
            self.assertEqual(cart.direction, direction)
        actor.x, actor.y, actor.direction = 100, 500, 'right'
        cart.follow(actor)
        self.assertTrue(can_stand(cart.x, cart.y, 24))
        self.assertGreater(cart.x, actor.x)

    def test_weight_changes_speed_and_has_positive_floor(self):
        from market_balance import movement_speed
        cart = Cart(Actor())
        self.assertAlmostEqual(movement_speed(None), 420)
        self.assertAlmostEqual(movement_speed(None, enemy=True), 345)
        self.assertEqual(movement_speed(cart), 300)
        cart.inventory = {'milk': 5}
        self.assertEqual(movement_speed(cart), 270)
        self.assertEqual(movement_speed(cart, enemy=True), 195)
        cart.inventory['milk'] = 1000
        self.assertEqual(movement_speed(cart), 120)

    def test_tteok_overrides_chase_and_cart_flee_then_resumes(self):
        from market_dokkaebi import Dokkaebi
        from market_tteok import DroppedTteok
        for carrying in (False, True):
            with self.subTest(carrying=carrying):
                enemy = Dokkaebi(500, 500)
                if carrying:
                    enemy.cart = Cart(enemy)
                    enemy.cart.inventory = {'milk': 3}
                player = Actor(x=500, y=1000)
                food = [DroppedTteok(500, 700, 'white')]
                enemy.update(.05, player, [enemy], food)
                self.assertEqual(enemy.behavior, 'lure')
                self.assertGreater(enemy.y, 500)
                for _ in range(100):
                    enemy.update(.05, player, [enemy], food)
                    if enemy.behavior == 'eat':
                        break
                self.assertEqual(enemy.behavior, 'eat')
                self.assertEqual(len(food), 1)
                self.assertIs(food[0].eater, enemy)
                self.assertEqual(enemy.eating_in, 3)
                position = enemy.x, enemy.y
                for _ in range(59):
                    enemy.update(.05, player, [enemy], food)
                    self.assertEqual((enemy.x, enemy.y), position)
                    self.assertTrue(food)
                    self.assertFalse(enemy.moving)
                enemy.update(.05, player, [enemy], food)
                self.assertFalse(food)
                self.assertNotEqual((enemy.x, enemy.y), position)
                self.assertEqual(enemy.behavior, 'flee' if carrying else 'chase')
                if carrying:
                    self.assertEqual(enemy.cart.inventory, {'milk': 3})

    def test_one_tteok_cannot_be_eaten_by_two_enemies(self):
        from market_dokkaebi import Dokkaebi
        from market_tteok import DroppedTteok
        enemies = [Dokkaebi(500, 700), Dokkaebi(500, 580)]
        player = Actor(x=500, y=1200)
        food = [DroppedTteok(500, 700, 'green')]
        for enemy in reversed(enemies):
            enemy.update(.01, player, enemies, food)
        self.assertEqual(len(food), 1)
        self.assertEqual(sum(enemy.eating_in > 0 for enemy in enemies), 1)
        enemies[1].update(.01, player, enemies, food)
        self.assertIsNone(enemies[1].lure)
        self.assertEqual(enemies[1].behavior, 'chase')

    def test_lure_range_and_shelf_detour(self):
        from market_dokkaebi import Dokkaebi, clear_path
        from market_tteok import DroppedTteok
        enemy = Dokkaebi(150, 1000)
        player = Actor(x=100, y=1500)
        far = [DroppedTteok(500, 1100, 'pink')]
        enemy.update(.01, player, [enemy], far)
        self.assertEqual(enemy.behavior, 'chase')
        food = [DroppedTteok(450, 1000, 'white')]
        for _ in range(80):
            previous = enemy.x, enemy.y
            enemy.update(.05, player, [enemy], food)
            self.assertEqual(enemy.behavior, 'lure')
            self.assertTrue(clear_path(previous, (enemy.x, enemy.y)))

    def test_identical_drops_have_distinct_identity(self):
        from market_tteok import TteokSupply
        supply = TteokSupply()
        actor = Actor()
        supply.use(actor)
        supply.use(actor)
        first, second = supply.dropped
        supply.dropped.remove(first)
        self.assertIs(supply.dropped[0], second)

    def test_lure_epsilon_and_food_under_player_do_not_stall(self):
        from market_dokkaebi import Dokkaebi
        from market_tteok import DroppedTteok
        for distance, player_y in ((24.0000000001, 1000), (120.0000000001, 700)):
            enemy = Dokkaebi(500, 700 - distance)
            player = Actor(x=500, y=player_y)
            food = [DroppedTteok(500, 700, 'white')]
            enemy.update(.01, player, [enemy], food)
            self.assertEqual(enemy.behavior, 'eat')
            self.assertTrue(food)
            player.y = 1000
            for _ in range(60):
                enemy.update(.05, player, [enemy], food)
            self.assertFalse(food)
            self.assertEqual(enemy.behavior, 'chase')
            self.assertTrue(enemy.moving)

    def test_theft_pause_stops_fleeing_but_food_still_has_priority(self):
        from market_dokkaebi import Dokkaebi
        from market_tteok import DroppedTteok
        enemy = Dokkaebi(500, 500, pause_in=1)
        enemy.cart = Cart(enemy)
        player = Actor(x=500, y=1000)
        for _ in range(10):
            enemy.update(.05, player)
        self.assertEqual(enemy.behavior, 'pause')
        self.assertEqual((enemy.x, enemy.y), (500, 500))
        food = [DroppedTteok(500, 700, 'white')]
        enemy.update(.05, player, [enemy], food)
        self.assertEqual(enemy.behavior, 'lure')
        self.assertGreater(enemy.y, 500)

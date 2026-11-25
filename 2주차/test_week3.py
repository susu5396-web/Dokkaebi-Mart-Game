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
        self.assertEqual(movement_speed(cart, enemy=True), 240)
        cart.inventory['milk'] = 1000
        self.assertEqual(movement_speed(cart), 120)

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

    def test_cart_follows_corner_and_stops(self):
        actor = Actor(x=100, y=500, direction='up')
        cart = Cart(actor)
        for y in range(490, 99, -10):
            actor.y = y
            cart.follow(actor)
            self.assertTrue(can_stand(cart.x, cart.y, 24))
        for x in range(110, 501, 10):
            actor.x = x
            cart.follow(actor)
            self.assertTrue(can_stand(cart.x, cart.y, 24))
        self.assertEqual((cart.x, cart.y), (440, 100))
        self.assertEqual(cart.direction, 'right')
        before = cart.x, cart.y, list(cart.trail)
        cart.follow(actor)
        self.assertEqual((cart.x, cart.y, cart.trail), before)

"""바늘 미니게임의 보상, 난이도, 입력 경계를 검사한다."""
import unittest
import pico2d as p
from market_preparation import Preparation, FEEDBACK_SECONDS
from market_tteok import TteokSupply


class PreparationTests(unittest.TestCase):
    def test_all_rewards_and_exactly_five_attempts(self):
        for successes in range(6):
            game = Preparation()
            for i in range(5):
                game.phase = game.target_center if i < successes else .01
                self.assertTrue(game.stop())
                game.update(FEEDBACK_SECONDS)
            self.assertTrue(game.done)
            self.assertEqual(game.reward, min(5, successes + 1))
            self.assertFalse(game.stop())
            self.assertEqual(len(game.results), 5)

    def test_each_attempt_increases_speed_and_moves_target(self):
        game = Preparation()
        initial = game.speed, game.zone_width
        first_target = game.target_index
        game.phase = 0
        game.stop()
        self.assertGreater(game.speed, initial[0])
        self.assertEqual(game.zone_width, initial[1])
        self.assertEqual(game.target_index, first_target)
        game.update(FEEDBACK_SECONDS)
        self.assertLess(game.zone_width, initial[1])
        self.assertNotEqual(game.target_index, first_target)
        for attempt in range(1, 5):
            self.assertAlmostEqual(game.zone_width, initial[1] - .03 * attempt)
            game.phase = 0
            game.stop()
            self.assertAlmostEqual(game.zone_width, initial[1] - .03 * attempt)
            game.update(FEEDBACK_SECONDS)

    def test_bouncing_and_exact_zone_edges(self):
        game = Preparation()
        game.update(1000)
        self.assertTrue(0 <= game.position <= 1)
        game.phase = game.target_center + game.zone_width / 2
        game.stop()
        self.assertTrue(game.results[0])

    def test_held_space_cannot_consume_multiple_attempts(self):
        game = Preparation()
        event = p.SDL_Event()
        event.type = p.SDL_KEYDOWN
        event.key.keysym.sym = p.SDLK_SPACE
        game.handle(event)
        game.update(1)
        game.handle(event)
        event.key.repeat = 1
        game.handle(event)
        self.assertEqual(len(game.results), 1)
        event.type = p.SDL_KEYUP
        game.handle(event)
        event.type, event.key.repeat = p.SDL_KEYDOWN, 0
        game.handle(event)
        self.assertEqual(len(game.results), 2)

    def test_supply_supports_one_through_five_and_zero_floor(self):
        for count in range(1, 6):
            supply = TteokSupply(count)
            for expected in range(count - 1, -1, -1):
                self.assertTrue(supply.spend())
                self.assertEqual(supply.remaining, expected)
            self.assertFalse(supply.spend())
            self.assertEqual(supply.remaining, 0)
        for invalid in (0, 6, -1, True):
            with self.assertRaises(ValueError):
                TteokSupply(invalid)

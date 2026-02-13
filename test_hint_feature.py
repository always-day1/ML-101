import unittest
from unittest.mock import MagicMock
from bulls_and_cows import BullsAndCowsGame, RandomSecretGenerator

class TestHintFeature(unittest.TestCase):
    def setUp(self):
        self.mock_generator = MagicMock(spec=RandomSecretGenerator)
        self.mock_generator.generate.return_value = "1234"
        self.game = BullsAndCowsGame(self.mock_generator, hints_allowed=True)

    def test_even_odd_count(self):
        # Secret is "1234" -> 1,3 are odd; 2,4 are even. 2 even, 2 odd.
        hint = self.game.generate_hint_message("5678")
        self.assertIn("There are 2 even and 2 odd number.", hint)

    def test_assertion_bull(self):
        # Secret "1234", Guess "1567". 1 is a bull (valid assertion).
        hint = self.game.generate_hint_message("1567")
        self.assertIn("1 is a valid assertion.", hint)

    def test_assertion_cow(self):
        # Secret "1234", Guess "5167". 1 is a cow (valid assertion).
        hint = self.game.generate_hint_message("5167")
        self.assertIn("1 is a valid assertion.", hint)

    def test_wrong_position(self):
        # Secret "1234", Guess "5167". 1 is a cow.
        hint = self.game.generate_hint_message("5167")
        self.assertIn("The digit 1 is not in the right position.", hint)

    def test_bulls_and_cows_count_in_hint(self):
        # Secret "1234", Guess "5219"
        # 2 is in secret (pos 1 vs pos 1) -> Bull
        # 1 is in secret (pos 0 vs pos 2) -> Cow
        # 5, 9 not in secret.
        # Expect 1 bull, 1 cow.
        hint = self.game.generate_hint_message("5219")
        # Bulls and cows count is NO LONGER part of the hint message in the refactored version
        # self.assertIn("1 bull, 1 cow.", hint) 
        # Test assertion logic - could be either 1 or 2.
        match_assertion = "2 is a valid assertion." in hint or "1 is a valid assertion." in hint
        self.assertTrue(match_assertion, "Should assert a valid digit (1 or 2)")

    def test_hints_disabled_by_default(self):
        game_no_hint = BullsAndCowsGame(self.mock_generator) # default hints_allowed=False
        self.assertFalse(game_no_hint.hints_allowed)

if __name__ == '__main__':
    unittest.main()

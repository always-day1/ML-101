import unittest
from io import StringIO
from unittest.mock import patch, MagicMock
import os
import sys

# Add the current directory to sys.path to import the game module
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from bulls_and_cows import BullsAndCowsGame, SecretGenerator, RandomSecretGenerator

class MockSecretGenerator(SecretGenerator):
    def __init__(self, secret):
        self.secret = secret

    def generate(self):
        return self.secret

class TestBullsAndCowsGame(unittest.TestCase):
    def setUp(self):
        self.generator = MockSecretGenerator("1234")
        self.game = BullsAndCowsGame(self.generator)

    def test_validation_valid(self):
        valid, msg = self.game.validate_guess("5678")
        self.assertTrue(valid)
        self.assertEqual(msg, "")

    def test_validation_length(self):
        valid, msg = self.game.validate_guess("123")
        self.assertFalse(valid)
        self.assertEqual(msg, "Input must be exactly 4 digits.")

    def test_validation_numeric(self):
        valid, msg = self.game.validate_guess("abcd")
        self.assertFalse(valid)
        self.assertEqual(msg, "Input must be numeric.")

    def test_validation_start_zero(self):
        valid, msg = self.game.validate_guess("0123")
        self.assertFalse(valid)
        self.assertEqual(msg, "Input cannot start with 0.")

    def test_validation_unique(self):
        valid, msg = self.game.validate_guess("1123")
        self.assertFalse(valid)
        self.assertEqual(msg, "Digits must be unique.")

    def test_bulls_and_cows_win(self):
        bulls, cows = self.game.calculate_bulls_and_cows("1234")
        self.assertEqual(bulls, 4)
        self.assertEqual(cows, 0)

    def test_bulls_and_cows_partial(self):
        # 1 is bull (pos 0), 2 is bull (pos 1), 4 is cow (pos 2->3), 3 is cow (pos 3->2)
        # Secret: 1234
        # Guess:  1243
        bulls, cows = self.game.calculate_bulls_and_cows("1243")
        self.assertEqual(bulls, 2)
        self.assertEqual(cows, 2)

    def test_bulls_and_cows_none(self):
        bulls, cows = self.game.calculate_bulls_and_cows("5678")
        self.assertEqual(bulls, 0)
        self.assertEqual(cows, 0)

    @patch('sys.stdout', new_callable=StringIO)
    def test_lucky_strike_message(self, mock_stdout):
        # We need to simulate the play loop for checking print output, 
        # but calculate_bulls_and_cows doesn't print. 
        # The printing happens in play(). 
        # Let's mock input to play one round.
        
        with patch('builtins.input', side_effect=["5678", "1234"]): 
            # 1st guess: 5678 (0B 0C) -> Should print Lucky strike
            # 2nd guess: 1234 (WIN) -> Should exit
            self.game.play()
            
        output = mock_stdout.getvalue()
        self.assertIn("Lucky strike!!!", output)
        self.assertIn("WIN!", output)

class TestRandomSecretGenerator(unittest.TestCase):
    def setUp(self):
        self.test_history_file = 'test_secret_history.txt'
        if os.path.exists(self.test_history_file):
            os.remove(self.test_history_file)
        self.generator = RandomSecretGenerator(history_file=self.test_history_file)

    def tearDown(self):
        if os.path.exists(self.test_history_file):
            os.remove(self.test_history_file)

    def test_generate_format(self):
        secret = self.generator.generate()
        self.assertTrue(secret.isdigit())
        self.assertEqual(len(secret), 4)
        self.assertEqual(len(set(secret)), 4)
        self.assertNotEqual(secret[0], '0')

    def test_persistence(self):
        secret1 = self.generator.generate()
        
        # Create a new generator pointing to same file
        generator2 = RandomSecretGenerator(history_file=self.test_history_file)
        self.assertIn(secret1, generator2.history)
        
        # Generate another secret
        secret2 = generator2.generate()
        self.assertNotEqual(secret1, secret2)
        self.assertIn(secret2, generator2.history)

if __name__ == '__main__':
    unittest.main()

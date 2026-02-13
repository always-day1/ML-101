import random
import os
from abc import ABC, abstractmethod

class SecretGenerator(ABC):
    @abstractmethod
    def generate(self):
        """Generates a secret number string."""
        pass

class RandomSecretGenerator(SecretGenerator):
    def __init__(self, history_file='secret_history.txt'):
        self.history_file = history_file
        self.history = self._load_history()

    def _load_history(self):
        if not os.path.exists(self.history_file):
            return set()
        with open(self.history_file, 'r') as f:
            return set(line.strip() for line in f)

    def _save_history(self, secret):
        with open(self.history_file, 'a') as f:
            f.write(secret + '\n')
        self.history.add(secret)

    def generate(self):
        while True:
            digits = list(range(10))
            random.shuffle(digits)
            if digits[0] == 0:
                digits[0], digits[1] = digits[1], digits[0]
            secret = "".join(map(str, digits[:4]))
            
            if secret not in self.history:
                self._save_history(secret)
                return secret
            
            # Safety break if we run out of unique numbers (unlikely for 4 digits but good practice)
            if len(self.history) >= 9 * 9 * 8 * 7: 
                 raise RuntimeError("All possible numbers have been used!")

class BullsAndCowsGame:
    def __init__(self, secret_generator: SecretGenerator):
        self.secret_generator = secret_generator
        self.secret = self.secret_generator.generate()
        self.attempts = 7

    def validate_guess(self, guess):
        if not guess.isdigit():
            return False, "Input must be numeric."
        if len(guess) != 4:
            return False, "Input must be exactly 4 digits."
        if guess[0] == '0':
             return False, "Input cannot start with 0."
        if len(set(guess)) != 4:
            return False, "Digits must be unique."
        return True, ""

    def calculate_bulls_and_cows(self, guess):
        bulls = 0
        cows = 0
        for i in range(4):
            if guess[i] == self.secret[i]:
                bulls += 1
            elif guess[i] in self.secret:
                cows += 1
        return bulls, cows

    def play(self):
        print("Welcome to Bulls and Cows!")
        print("Guess the 4-digit number (unique digits, cannot start with 0).")
        print("You have 7 attempts.")
        
        for attempt in range(1, self.attempts + 1):
            while True:
                try:
                    guess = input(f"Attempt {attempt}/{self.attempts}: ")
                    is_valid, message = self.validate_guess(guess)
                    if is_valid:
                        break
                    print(f"Invalid input: {message}")
                except (EOFError, KeyboardInterrupt):
                    print("\nGame interrupted. Exiting.")
                    return

            bulls, cows = self.calculate_bulls_and_cows(guess)
            
            if bulls == 4:
                print(f"WIN! You guessed the number {self.secret} correctly in {attempt} attempts!")
                return
            
            if bulls == 0 and cows == 0:
                print("Lucky strike!!!")
            else:
                print(f"Tip: {bulls} bulls, {cows} cows")
            
        print(f"You lost! The number was {self.secret}.")

def main():
    # Use absolute path for history file to avoid CWD issues
    history_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'secret_history.txt')
    generator = RandomSecretGenerator(history_file=history_path)
    game = BullsAndCowsGame(generator)
    game.play()

if __name__ == "__main__":
    main()

import random
import os
import argparse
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
    def __init__(self, secret_generator: SecretGenerator, hints_allowed=False):
        self.secret_generator = secret_generator
        self.secret = self.secret_generator.generate()
        self.attempts = 7
        self.hints_allowed = hints_allowed
        self.hints_used = 0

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

    def generate_hint_message(self, guess):
        # 1. Asserted digits info
        asserted_digits = [d for d in guess if d in self.secret]
        assertion_msg = ""
        if asserted_digits:
            digit = random.choice(asserted_digits)
            assertion_msg = f"{digit} is a valid assertion."
        
        # 2. Wrong position info (Cows)
        cow_digits = [d for i, d in enumerate(guess) if d in self.secret and d != self.secret[i]]
        position_msg = ""
        if cow_digits:
            digit = random.choice(cow_digits)
            position_msg = f"The digit {digit} is not in the right position."
            
        # 3. Even/Odd count of the SECRET number
        evens = sum(1 for d in self.secret if int(d) % 2 == 0)
        odds = 4 - evens
        count_msg = f"There are {evens} even and {odds} odd number."
        
        messages = [
            assertion_msg,
            position_msg,
            count_msg
        ]
        # Filter out empty messages
        return "\n- ".join([m for m in messages if m])

    def play(self):
        print("Welcome to Bulls and Cows!")
        print("Guess the 4-digit number (unique digits, cannot start with 0).")
        print("You have 7 attempts.")
        if self.hints_allowed:
             print("Hints are enabled. Type 'hint <guess>' to make a guess and reveal a hint if incorrect.")
             print("Type 'hint' to reveal a hint for the previous guess.")
        
        last_guess = None
        attempt = 1
        
        while attempt <= self.attempts:
            try:
                user_input = input(f"Attempt {attempt}/{self.attempts}: ").strip()
                
                request_hint = False
                guess_to_process = None
                
                # Case 1: "hint <number>" -> Guess + Request Hint
                if user_input.startswith("hint "):
                    parts = user_input.split()
                    if len(parts) == 2:
                        guess_to_process = parts[1]
                        request_hint = True
                    else:
                        print("Invalid hint format. Use: hint <number>")
                        continue
                
                # Case 2: "hint" -> Request Hint on last_guess
                elif user_input == "hint":
                    if not self.hints_allowed:
                        print("Hints are disabled in this game mode.")
                        continue
                        
                    if not last_guess:
                         print("No previous guess to hint on. Please make a guess first or use 'hint <number>'.")
                         continue
                    
                    if self.hints_used >= 1:
                         print("You have already used your hint.")
                         continue
                         
                    self.hints_used += 1
                    hint_msg = self.generate_hint_message(last_guess)
                    print(f"- {hint_msg}")
                    continue # Does NOT consume an attempt
                
                # Case 3: "<number>" -> Standard Guess
                else:
                    guess_to_process = user_input

                # Validate the guess
                is_valid, message = self.validate_guess(guess_to_process)
                if not is_valid:
                    print(f"Invalid input: {message}")
                    continue

                # Process the guess
                last_guess = guess_to_process
                bulls, cows = self.calculate_bulls_and_cows(guess_to_process)
                
                if bulls == 4:
                    print(f"WIN! You guessed the number {self.secret} correctly in {attempt} attempts!")
                    return

                # It's an incorrect guess, show standard feedback
                if bulls == 0 and cows == 0:
                    print("Lucky strike!!!")
                else:
                    print(f"Tip: {bulls} bulls, {cows} cows")
                
                # If it was a "hint <number>" request, show the hint now
                if request_hint:
                    if not self.hints_allowed:
                         print("Hints are disabled in this game mode.")
                         # We still count the attempt because they made a valid guess
                    elif self.hints_used >= 1:
                         print("You have already used your hint.")
                    else:
                        self.hints_used += 1
                        hint_msg = self.generate_hint_message(guess_to_process)
                        print(f"- {hint_msg}")

                attempt += 1

            except (EOFError, KeyboardInterrupt):
                print("\nGame interrupted. Exiting.")
                return
            
        print(f"You lost! The number was {self.secret}.")

def main():
    parser = argparse.ArgumentParser(description="Bulls and Cows Game")
    parser.add_argument("--hints", action="store_true", help="Enable hints mode")
    args = parser.parse_args()

    # Use absolute path for history file to avoid CWD issues
    history_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'secret_history.txt')
    generator = RandomSecretGenerator(history_file=history_path)
    game = BullsAndCowsGame(generator, hints_allowed=args.hints)
    game.play()

if __name__ == "__main__":
    main()

import random
import time

# Enhanced Encryption Problems Setup
problems = {
    "easy": [
        {"cipher": "Khoor", "type": "Caesar", "shift": 3, 
         "hints": ["This uses a Caesar cipher", "Each letter is shifted by the same amount", "The shift is 3 positions forward"]},
        {"cipher": "Xlmw mw e xiwx", "type": "Caesar", "shift": 4, 
         "hints": ["Caesar cipher - letters are shifted", "Try shifting each letter backward", "Shift amount is 4"]},
        {"cipher": "Ymnx nx f qjxxflj", "type": "Caesar", "shift": 5, 
         "hints": ["Classic Caesar cipher", "Shift each letter backward in the alphabet", "The magic number is 5"]},
        {"cipher": "Wklv lv hdvb", "type": "Caesar", "shift": 3,
         "hints": ["Another Caesar cipher", "Same shift as the first problem", "Shift is 3 positions"]}
    ],
    "medium": [
        {"cipher": "LXFOPVEFRNHR", "type": "Vigenere", "key": "LEMON", 
         "hints": ["This uses a Vigenère cipher", "The key is a yellow citrus fruit", "Key: L-E-M-O-N"]},
        {"cipher": "VJKUBKUBCBOGUUCIG", "type": "Caesar", "shift": 2, 
         "hints": ["Still a Caesar cipher, but harder to spot", "Small shift amount", "Try shift of 2"]},
        {"cipher": "NCEEMM", "type": "Caesar", "shift": 2, 
         "hints": ["A common greeting", "Caesar cipher with small shift", "Shift by 2"]},
        {"cipher": "BFKKQ IQTKF", "type": "Vigenère", "key": "HELLO", 
         "hints": ["Vigenère cipher with a greeting as key", "Key is what you say when you meet someone", "H-E-L-L-O"]}
    ],
    "hard": [
        {"cipher": "DSSHZQ", "type": "Caesar", "shift": 19, 
         "hints": ["Large shift value", "Think about reverse shifts", "19 forward = 7 backward"]},
        {"cipher": "QPWKA JWJA", "type": "Vigenere", "key": "KEY", 
         "hints": ["Vigenère with simple key", "The key unlocks doors", "Three letter key"]},
        {"cipher": "XOXKR XQEB", "type": "Vigenere", "key": "MATH", 
         "hints": ["Academic subject key", "Numbers and equations", "Four letters"]},
        {"cipher": "ROVVY JVYOK", "type": "Vigenere", "key": "CRYPTO",
         "hints": ["Related to the game theme", "What this whole game is about", "Six letter word"]}
    ]
}

class CryptographyGame:
    def __init__(self):
        self.score = 0
        self.total_problems = 0
        self.problems_solved = 0
        self.current_level = ""
        
    def display_title(self):
        print("=" * 50)
        print("      CRYPTOGRAPHY CHALLENGE GAME ")
        print("=" * 50)
        print("Decode the encrypted messages to advance!")
        print("Type 'hint' for a clue, 'skip' to skip problem")
        print("=" * 50)
    
    def caesar_decrypt(self, cipher, shift):
        decrypted = ""
        for c in cipher:
            if c.isalpha():
                base = ord('A') if c.isupper() else ord('a')
                decrypted += chr((ord(c) - base - shift) % 26 + base)
            else:
                decrypted += c
        return decrypted
    
    def vigenere_decrypt(self, cipher, key):
        key = key.upper()
        decrypted = ""
        key_index = 0
        for c in cipher:
            if c.isalpha():
                shift = ord(key[key_index % len(key)]) - ord('A')
                base = ord('A') if c.isupper() else ord('a')
                decrypted += chr((ord(c) - base - shift) % 26 + base)
                key_index += 1
            else:
                decrypted += c
        return decrypted
    
    def get_correct_answer(self, problem):
        if problem["type"] == "Caesar":
            return self.caesar_decrypt(problem["cipher"], problem["shift"])
        else:
            return self.vigenere_decrypt(problem["cipher"], problem["key"])
    
    def calculate_points(self, attempts_used, hints_used, level):
        base_points = {"easy": 10, "medium": 20, "hard": 30}
        points = base_points[level]
        
        # Bonus for fewer attempts
        if attempts_used == 1:
            points += 10
        elif attempts_used == 2:
            points += 5
        
        # Penalty for hints
        points -= hints_used * 2
        
        return max(points, 1)  # Minimum 1 point
    
    def play_level(self, level):
        self.current_level = level
        print(f"\n {level.upper()} LEVEL ")
        print(f"Welcome to {level} difficulty!")
        
        level_problems = problems[level].copy()
        random.shuffle(level_problems)  # Randomize order
        
        level_score = 0
        problems_in_level = len(level_problems)
        
        for idx, problem in enumerate(level_problems, 1):
            print(f"\n Problem {idx}/{problems_in_level}")
            print(f"Encrypted message: {problem['cipher']}")
            
            attempts = 3
            hints_used = 0
            solved = False
            
            while attempts > 0 and not solved:
                print(f"\n Attempts remaining: {attempts}")
                user_input = input("Your answer (or 'hint'/'skip'): ").strip()
                
                if user_input.lower() == 'hint':
                    if hints_used < len(problem['hints']):
                        print(f" Hint {hints_used + 1}: {problem['hints'][hints_used]}")
                        hints_used += 1
                    else:
                        print(" No more hints available!")
                    continue
                
                elif user_input.lower() == 'skip':
                    correct = self.get_correct_answer(problem)
                    print(f" Skipped! The answer was: {correct}")
                    break
                
                else:
                    correct = self.get_correct_answer(problem)
                    
                    if user_input.upper() == correct.upper():
                        points = self.calculate_points(4 - attempts, hints_used, level)
                        self.score += points
                        level_score += points
                        self.problems_solved += 1
                        print(f" Correct! +{points} points")
                        solved = True
                    else:
                        attempts -= 1
                        if attempts > 0:
                            print(" Wrong! Try again.")
                        else:
                            print(f"Out of attempts! Correct answer: {correct}")
                
                self.total_problems += 1
            
            time.sleep(1)  # Brief pause between problems
        
        print(f"\n {level.upper()} LEVEL COMPLETE!")
        print(f"Level Score: {level_score} points")
        print(f"Total Score: {self.score} points")
    
    def display_final_score(self):
        print("\n" + "=" * 50)
        print("            FINAL RESULTS ")
        print("=" * 50)
        print(f"Total Score: {self.score} points")
        print(f"Problems Solved: {self.problems_solved}/{self.total_problems}")
        
        if self.total_problems > 0:
            success_rate = (self.problems_solved / self.total_problems) * 100
            print(f"Success Rate: {success_rate:.1f}%")
        
        # Performance ranking
        if self.score >= 200:
            rank = "CRYPTOGRAPHY MASTER!"
        elif self.score >= 150:
            rank = "CIPHER EXPERT!"
        elif self.score >= 100:
            rank = "CODE BREAKER!"
        elif self.score >= 50:
            rank = "PUZZLE SOLVER!"
        else:
            rank = "BEGINNER DECODER"
        
        print(f"Rank: {rank}")
        print("=" * 50)
    
    def play_game(self):
        self.display_title()
        
        # Ask if player wants instructions
        show_instructions = input("\nWould you like to see the instructions? (y/n): ").lower() == 'y'
        
        if show_instructions:
            print("\nINSTRUCTIONS:")
            print("• Decode encrypted messages by figuring out the cipher")
            print("• Caesar cipher: Letters shifted by fixed amount")
            print("• Vigenère cipher: Letters shifted using a keyword")
            print("• Use 'hint' to get clues (costs points)")
            print("• Use 'skip' to move to next problem")
            print("• Fewer attempts = more points!")
        
        levels = ["easy", "medium", "hard"]
        
        for level in levels:
            proceed = input(f"\nReady for {level.upper()} level? (y/n): ").lower()
            if proceed == 'y':
                self.play_level(level)
            else:
                print(f"Skipping {level} level...")
        
        self.display_final_score()
        
        play_again = input("\nWould you like to play again? (y/n): ").lower()
        if play_again == 'y':
            self.__init__()  
            self.play_game()
        else:
            print("Thanks for playing!")

# Run the game
if __name__ == "__main__":
    game = CryptographyGame()
    game.play_game()

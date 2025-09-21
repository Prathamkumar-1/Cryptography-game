import random

# Encryption Problems Setup
problems = {
    "easy": [
        {"cipher": "Khoor", "type": "Caesar", "shift": 3, "hint": "Caesar cipher with shift 3"},
        {"cipher": "Xlmw mw e xiwx", "type": "Caesar", "shift": 4, "hint": "Caesar cipher with shift 4"},
        {"cipher": "Ymnx nx f qjxxflj", "type": "Caesar", "shift": 5, "hint": "Shifted letters, common cipher"}
    ],
    "medium": [
        {"cipher": "LXFOPVEFRNHR", "type": "Vigenere", "key": "LEMON", "hint": "Key is a fruit"},
        {"cipher": "VJKUBKUBCBOGUUCIG", "type": "Caesar", "shift": 2, "hint": "Very popular symmetric shift"},
        {"cipher": "NCEEMM", "type": "Caesar", "shift": 2, "hint": "Common greeting"}
    ],
    "hard": [
        {"cipher": "DSSHZQ", "type": "Caesar", "shift": 19, "hint": "Think reverse alphabet shift"},
        {"cipher": "QPWKA JWJA", "type": "Vigenere", "key": "KEY", "hint": "The keyword is literally 'KEY'"},
        {"cipher": "XOXKR XQEB", "type": "Vigenere", "key": "MATH", "hint": "Key relates to numbers"}
    ]
}

def caesar_decrypt(cipher, shift):
    decrypted = ""
    for c in cipher:
        if c.isalpha():
            base = ord('A') if c.isupper() else ord('a')
            decrypted += chr((ord(c) - base - shift) % 26 + base)
        else:
            decrypted += c
    return decrypted

def vigenere_decrypt(cipher, key):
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

# Game Function
def play_game():
    print("\n=== Welcome to the Cryptography Game ===")
    levels = ["easy", "medium", "hard"]
    for level in levels:
        print(f"\n--- {level.upper()} LEVEL ---")
        for idx, problem in enumerate(problems[level], 1):
            attempts = 3
            solved = False
            print(f"\nProblem {idx}: {problem['cipher']}")
            print(f"Hint: {problem['hint']}")
            
            while attempts > 0 and not solved:
                guess = input(f"Your decryption attempt ({attempts} left): ").strip()
                
                if problem["type"] == "Caesar":
                    correct = caesar_decrypt(problem["cipher"], problem["shift"])
                else:
                    correct = vigenere_decrypt(problem["cipher"], problem["key"])
                
                if guess.upper() == correct.upper():
                    print("Correct!")
                    solved = True
                else:
                    attempts -= 1
                    if attempts > 0:
                        print("Wrong! Try again.")
                    else:
                        print(f"Out of attempts! Correct answer: {correct}")
    print("\nGame Over! Thanks for playing!")

# Run the game
if __name__ == "__main__":
    play_game()

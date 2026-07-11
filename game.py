"""
Cryptography Challenge Game
===========================

An interactive, terminal-based cryptography game. Players progressively
decrypt encrypted texts across three difficulty tiers (easy, medium, hard)
with limited attempts, hint support, score tracking, a saved high score,
and increasing difficulty as they advance.

Cipher types:
    - Caesar      : fixed alphabet shift
    - Atbash      : reversed alphabet (A<->Z, B<->Y, ...)
    - Vigenere    : poly-alphabetic shift using a keyword

Controls (in-game):
    - Type your decrypted answer and press Enter
    - 'hint'  : reveal a clue (costs points, limited per problem)
    - 'skip'  : give up the current problem and reveal the answer
    - 'quit'  : exit the game immediately

Author: Prathamkumar-1
"""

import json
import os
import random
import time

# --------------------------------------------------------------------------- #
# Problem bank.
# Each problem stores its cipher text, the cipher type, the key/shift needed
# to decrypt it, and 3 progressive hints (vague -> specific).
# --------------------------------------------------------------------------- #
# Each plaintext is encrypted with the *matching* cipher/key/shift, so every
# problem is genuinely solvable. Plaintexts are stored for reference and used to
# regenerate the cipher text, guaranteeing the (type, key, cipher) tuple is always
# internally consistent.
PLAINTEXT_BANK = {
    "easy": [
        {"plaintext": "HELLO WORLD",  "type": "Caesar",  "shift": 3},
        {"plaintext": "THIS IS A TEST", "type": "Caesar", "shift": 4},
        {"plaintext": "GOOD JOB",     "type": "Caesar",  "shift": 5},
        {"plaintext": "THIS IS EASY", "type": "Caesar",  "shift": 3},
        {"plaintext": "HELLO WORLD",  "type": "Atbash"},
    ],
    "medium": [
        {"plaintext": "ATTACKATDAWN", "type": "Vigenere", "key": "LEMON"},
        {"plaintext": "THIS IS A MESSAGE", "type": "Caesar", "shift": 2},
        {"plaintext": "GOOD MORNING", "type": "Caesar",   "shift": 2},
        {"plaintext": "HELLO WORLD",  "type": "Vigenere", "key": "HELLO"},
        {"plaintext": "ANDREW WOOD",  "type": "Atbash"},
    ],
    "hard": [
        {"plaintext": "BREAK THIS",   "type": "Caesar",  "shift": 19},
        {"plaintext": "DECODE ME",    "type": "Vigenere", "key": "KEY"},
        {"plaintext": "HARD LEVEL",   "type": "Vigenere", "key": "MATH"},
        {"plaintext": "FINAL BOSS",   "type": "Vigenere", "key": "CRYPTO"},
        {"plaintext": "UNITED STATES", "type": "Atbash"},
    ],
}

# Progressive hints per problem (vague -> specific). Indexed by plaintext.
HINTS = {
    "HELLO WORLD": {
        "Caesar": [
            "This is a Caesar cipher.",
            "Every letter is shifted by the same amount.",
            "The shift is 3 positions forward.",
        ],
        "Atbash": [
            "The alphabet is mirrored.",
            "A becomes Z, B becomes Y, and so on.",
            "It is called the Atbash cipher.",
        ],
        "Vigenere": [
            "Vigenere cipher with a greeting as the key.",
            "The key is what you say when you meet someone.",
            "Key: H-E-L-L-O.",
        ],
    },
    "THIS IS A TEST": [
        "Caesar cipher again.",
        "Try shifting each letter backward.",
        "The shift amount is 4.",
    ],
    "GOOD JOB": [
        "Classic Caesar cipher.",
        "Shift every letter backward through the alphabet.",
        "The magic number is 5.",
    ],
    "THIS IS EASY": [
        "Another Caesar cipher.",
        "Same shift as the very first problem.",
        "Shift is 3 positions.",
    ],
    "ATTACKATDAWN": [
        "This uses a Vigenere cipher.",
        "The key is a yellow citrus fruit.",
        "Key: L-E-M-O-N.",
    ],
    "THIS IS A MESSAGE": [
        "Still a Caesar cipher, but harder to spot.",
        "A small shift amount.",
        "Try a shift of 2.",
    ],
    "GOOD MORNING": [
        "A common friendly greeting.",
        "Caesar cipher with a small shift.",
        "Shift by 2.",
    ],
    "ANDREW WOOD": [
        "The alphabet is flipped.",
        "Z <-> A, M <-> N ...",
        "Atbash cipher.",
    ],
    "BREAK THIS": [
        "A large shift value.",
        "Think in terms of reverse shifts.",
        "19 forward is the same as 7 backward.",
    ],
    "DECODE ME": [
        "Vigenere with a simple key.",
        "The key unlocks doors.",
        "Three-letter key.",
    ],
    "HARD LEVEL": [
        "The key is an academic subject.",
        "Numbers and equations.",
        "Four-letter key.",
    ],
    "FINAL BOSS": [
        "Related to the game's theme.",
        "What this whole game is about.",
        "Six-letter word.",
    ],
    "UNITED STATES": [
        "The cipher reverses the alphabet.",
        "A <-> Z, F <-> U ...",
        "Atbash cipher.",
    ],
}


def _build_problem_bank():
    """Encrypt each plaintext with its cipher to build a consistent problem bank."""
    bank = {}
    for level, entries in PLAINTEXT_BANK.items():
        problems = []
        for entry in entries:
            kind = entry["type"]
            if kind == "Caesar":
                cipher = caesar_encrypt(entry["plaintext"], entry["shift"])
            elif kind == "Atbash":
                cipher = atbash_decrypt(entry["plaintext"])  # Atbash is its own inverse.
            elif kind == "Vigenere":
                cipher = vigenere_encrypt(entry["plaintext"], entry["key"])
            else:
                raise ValueError(f"Unknown cipher type: {kind}")

            # Look up hints: HELLO WORLD has per-cipher hints; others are keyed by plaintext.
            if entry["plaintext"] == "HELLO WORLD":
                hints = HINTS["HELLO WORLD"][kind]
            else:
                hints = HINTS[entry["plaintext"]]

            problem = {"cipher": cipher, "type": kind, "hints": hints}
            if "shift" in entry:
                problem["shift"] = entry["shift"]
            if "key" in entry:
                problem["key"] = entry["key"]
            problems.append(problem)
        bank[level] = problems
    return bank


def caesar_encrypt(plaintext, shift):
    """Encrypt with a Caesar shift (inverse of caesar_decrypt)."""
    out = []
    for ch in plaintext:
        if ch.isalpha():
            base = ord("A") if ch.isupper() else ord("a")
            out.append(chr((ord(ch) - base + shift) % 26 + base))
        else:
            out.append(ch)
    return "".join(out)


def vigenere_encrypt(plaintext, key):
    """Encrypt with a Vigenere key (inverse of vigenere_decrypt)."""
    key = "".join(ch for ch in key.upper() if ch.isalpha())
    if not key:
        return plaintext
    out = []
    key_index = 0
    for ch in plaintext:
        if ch.isalpha():
            shift = ord(key[key_index % len(key)]) - ord("A")
            base = ord("A") if ch.isupper() else ord("a")
            out.append(chr((ord(ch) - base + shift) % 26 + base))
            key_index += 1
        else:
            out.append(ch)
    return "".join(out)

# Difficulty scaling: attempts, hints, and scoring shrink/tighten per tier.
LEVEL_CONFIG = {
    "easy":   {"attempts": 4, "max_hints": 3, "base_points": 10},
    "medium": {"attempts": 3, "max_hints": 2, "base_points": 20},
    "hard":   {"attempts": 2, "max_hints": 1, "base_points": 30},
}

LEVELS = ["easy", "medium", "hard"]

# Persist the best score here so it survives between runs.
HIGH_SCORE_FILE = "highscore.json"


# --------------------------------------------------------------------------- #
# Small text helpers (kept dependency-free for portability).
# --------------------------------------------------------------------------- #
def clear_screen():
    """Clear the terminal in a cross-platform way."""
    os.system("cls" if os.name == "nt" else "clear")


def normalize(text):
    """Normalize an answer for comparison (uppercase, single-spaced, no punctuation)."""
    keep = "".join(ch for ch in text.upper() if ch.isalpha() or ch.isspace())
    return " ".join(keep.split())


def pause(prompt="Press Enter to continue..."):
    try:
        input(prompt)
    except EOFError:
        pass


# --------------------------------------------------------------------------- #
# Cipher implementations.
# --------------------------------------------------------------------------- #
def caesar_decrypt(cipher, shift):
    out = []
    for ch in cipher:
        if ch.isalpha():
            base = ord("A") if ch.isupper() else ord("a")
            out.append(chr((ord(ch) - base - shift) % 26 + base))
        else:
            out.append(ch)
    return "".join(out)


def atbash_decrypt(cipher):
    out = []
    for ch in cipher:
        if ch.isalpha():
            base = ord("A") if ch.isupper() else ord("a")
            # A<->Z, B<->Y, ... mirror around the alphabet's midpoint.
            out.append(chr(base + 25 - (ord(ch) - base)))
        else:
            out.append(ch)
    return "".join(out)


def vigenere_decrypt(cipher, key):
    key = "".join(ch for ch in key.upper() if ch.isalpha())
    if not key:
        return cipher
    out = []
    key_index = 0
    for ch in cipher:
        if ch.isalpha():
            shift = ord(key[key_index % len(key)]) - ord("A")
            base = ord("A") if ch.isupper() else ord("a")
            out.append(chr((ord(ch) - base - shift) % 26 + base))
            key_index += 1
        else:
            out.append(ch)
    return "".join(out)


def get_correct_answer(problem):
    """Decrypt a problem definition into its plaintext answer."""
    kind = problem["type"].lower()
    if kind == "caesar":
        return caesar_decrypt(problem["cipher"], problem["shift"])
    if kind == "atbash":
        return atbash_decrypt(problem["cipher"])
    if kind == "vigenere":
        return vigenere_decrypt(problem["cipher"], problem["key"])
    raise ValueError(f"Unknown cipher type: {problem['type']}")


# --------------------------------------------------------------------------- #
# High-score persistence.
# --------------------------------------------------------------------------- #
def load_high_score():
    try:
        with open(HIGH_SCORE_FILE, "r") as f:
            return int(json.load(f).get("high_score", 0))
    except (OSError, ValueError, json.JSONDecodeError):
        return 0


def save_high_score(score):
    try:
        with open(HIGH_SCORE_FILE, "w") as f:
            json.dump({"high_score": score}, f)
    except OSError:
        pass


# --------------------------------------------------------------------------- #
# The game.
# --------------------------------------------------------------------------- #
class CryptographyGame:
    def __init__(self):
        self.score = 0
        self.problems_attempted = 0
        self.problems_solved = 0
        self.hints_used_total = 0
        self.per_level = {level: {"solved": 0, "total": 0, "points": 0} for level in LEVELS}
        self.high_score = load_high_score()
        self.problem_bank = _build_problem_bank()

    # ----- presentation ---------------------------------------------------- #
    def display_title(self):
        clear_screen()
        print("=" * 56)
        print("           CRYPTOGRAPHY CHALLENGE GAME")
        print("=" * 56)
        print(" Decode the encrypted messages to advance through levels!")
        print(" Commands:  hint | skip | quit")
        print("-" * 56)
        print(f" Best Score So Far: {self.high_score}")
        print("=" * 56)

    def show_instructions(self):
        print("\nINSTRUCTIONS")
        print("  * Decode the encrypted message and type the plaintext.")
        print("  * Caesar cipher  : letters shifted by a fixed amount.")
        print("  * Atbash cipher  : the alphabet is reversed (A<->Z).")
        print("  * Vigenere cipher: letters shifted using a keyword.")
        print("  * Solve a level to UNLOCK the next one (increasing difficulty).")
        print("  * Attempts and hints become scarcer at higher levels.")
        print("  * Fewer attempts + fewer hints = more points.")
        pause()

    # ----- scoring --------------------------------------------------------- #
    def calculate_points(self, level, attempts_left, attempts_total, hints_used):
        """Points reward first-try wins and penalize hint use; never below 1.

        `attempts_used` counts the failed guesses consumed before the correct
        one, so a first-try win has attempts_used == 0.
        """
        base = LEVEL_CONFIG[level]["base_points"]
        attempts_used = attempts_total - attempts_left

        points = base
        if attempts_used == 0:
            points += 10  # solved on the first guess
        elif attempts_used == 1:
            points += 5   # solved on the second guess

        points -= hints_used * 2  # each hint costs a little
        return max(points, 1)

    # ----- core loop ------------------------------------------------------- #
    def play_problem(self, problem, level, idx, count):
        cfg = LEVEL_CONFIG[level]
        attempts = cfg["attempts"]
        max_hints = cfg["max_hints"]
        hints_used = 0
        solved = False
        points_earned = 0

        print(f"\n{'-' * 56}")
        print(f" Problem {idx}/{count}  [{level.upper()}]   Cipher type: {problem['type']}")
        print(f" Encrypted message: {problem['cipher']}")
        print(f" Attempts left: {attempts}   Hints available: {max(0, max_hints - hints_used)}")
        print("-" * 56)

        while attempts > 0:
            try:
                guess = input(" Your answer (or hint/skip/quit): ").strip()
            except EOFError:
                guess = "quit"

            cmd = guess.lower()

            if cmd == "quit":
                return False, points_earned, "quit"
            elif cmd == "skip":
                correct = get_correct_answer(problem)
                print(f"  -> Skipped. The answer was: {correct}")
                break
            elif cmd == "hint":
                if hints_used < max_hints:
                    print(f"  -> Hint {hints_used + 1}: {problem['hints'][hints_used]}")
                    hints_used += 1
                    self.hints_used_total += 1
                else:
                    print("  -> No more hints available for this level.")
                continue

            # Treat anything else as an answer attempt.
            self.problems_attempted += 1
            correct = get_correct_answer(problem)
            if normalize(guess) == normalize(correct):
                points_earned = self.calculate_points(
                    level, attempts, cfg["attempts"], hints_used
                )
                self.score += points_earned
                self.problems_solved += 1
                self.per_level[level]["solved"] += 1
                self.per_level[level]["points"] += points_earned
                solved = True
                print(f"  -> Correct! +{points_earned} points")
                break
            else:
                attempts -= 1
                if attempts > 0:
                    print(f"  -> Wrong. Attempts left: {attempts}")
                else:
                    print(f"  -> Out of attempts. The answer was: {correct}")
            self.per_level[level]["total"] += 1

        # Count problems the player saw (also counts skips/wrong-outs).
        self.per_level[level]["total"] += 1
        return solved, points_earned, None

    def play_level(self, level):
        cfg = LEVEL_CONFIG[level]
        print(f"\n{'=' * 56}")
        print(f"  {level.upper()} LEVEL  (attempts: {cfg['attempts']}, hints: {cfg['max_hints']})")
        print(f"{'=' * 56}")

        level_problems = self.problem_bank[level].copy()
        random.shuffle(level_problems)
        count = len(level_problems)

        for idx, problem in enumerate(level_problems, 1):
            solved, _, status = self.play_problem(problem, level, idx, count)
            if status == "quit":
                return "quit"
            time.sleep(0.6)

        solved_in_level = self.per_level[level]["solved"]
        print(f"\n  {level.upper()} LEVEL COMPLETE")
        print(f"  Solved {solved_in_level}/{count} problems")
        print(f"  Level points: {self.per_level[level]['points']}")
        print(f"  Running total: {self.score}")

        # Unlock rule: must solve at least half to advance (progressive gating).
        if level != "hard" and solved_in_level < (count + 1) // 2:
            print("\n  You didn't solve enough to unlock the next level.")
            return "locked"
        return "ok"

    # ----- endgame --------------------------------------------------------- #
    def display_final_score(self):
        clear_screen()
        print("\n" + "=" * 56)
        print("                  FINAL RESULTS")
        print("=" * 56)
        print(f"  Total Score      : {self.score}")
        if self.score > self.high_score:
            print("  *** NEW HIGH SCORE! ***")
            self.high_score = self.score
            save_high_score(self.high_score)
        print(f"  High Score       : {self.high_score}")
        print(f"  Problems Solved  : {self.problems_solved}/{self.problems_attempted}")
        print(f"  Hints Used       : {self.hints_used_total}")
        print("-" * 56)
        print("  Level breakdown:")
        for level in LEVELS:
            stat = self.per_level[level]
            print(
                f"    {level:<7} -> solved {stat['solved']:>2}/{stat['total']:>2} "
                f"| points {stat['points']:>3}"
            )
        print("-" * 56)

        if self.score >= 200:
            rank = "CRYPTOGRAPHY MASTER"
        elif self.score >= 150:
            rank = "CIPHER EXPERT"
        elif self.score >= 100:
            rank = "CODE BREAKER"
        elif self.score >= 50:
            rank = "PUZZLE SOLVER"
        else:
            rank = "BEGINNER DECODER"
        print(f"  Rank             : {rank}")
        print("=" * 56)

    # ----- top-level flow -------------------------------------------------- #
    def play(self):
        self.display_title()

        if input("\n See instructions? (y/n): ").strip().lower() == "y":
            self.show_instructions()

        for level in LEVELS:
            print(f"\n Ready for the {level.upper()} level? Current score: {self.score}")
            proceed = input(" Start level? (y/n): ").strip().lower()
            if proceed != "y":
                print(f" Skipping the {level} level.")
                continue

            result = self.play_level(level)
            if result == "quit":
                break
            if result == "locked":
                break

        self.display_final_score()


# --------------------------------------------------------------------------- #
# Entry point.
# --------------------------------------------------------------------------- #
def main():
    while True:
        game = CryptographyGame()
        game.play()

        again = input("\n Play again? (y/n): ").strip().lower()
        if again != "y":
            print(" Thanks for playing the Cryptography Challenge!")
            break


if __name__ == "__main__":
    main()

import random
import json
import os
import time

WORDS = [
    ("python", "a popular programming language"),
    ("elephant", "the largest land animal"),
    ("scramble", "to mix up letters"),
    ("keyboard", "what you type on"),
    ("volcano", "a mountain that erupts"),
    ("umbrella", "keeps you dry in rain"),
    ("chocolate", "a sweet treat"),
    ("telescope", "used to see distant stars"),
    ("penguin", "a flightless bird from Antarctica"),
    ("cactus", "a desert plant with spines"),
    ("lantern", "a portable light source"),
    ("dolphin", "an intelligent sea mammal"),
    ("pyramid", "an ancient triangular structure"),
    ("blanket", "keeps you warm at night"),
    ("compass", "tells you which direction is north"),
    ("library", "a place full of books"),
    ("hammock", "a hanging bed between two trees"),
    ("walrus", "a large Arctic marine mammal"),
    ("blizzard", "a severe snowstorm"),
    ("marathon", "a 26.2 mile race"),
]

LEADERBOARD_FILE = os.path.join(os.path.dirname(__file__), "leaderboard.json")


def load_leaderboard():
    if os.path.exists(LEADERBOARD_FILE):
        with open(LEADERBOARD_FILE) as f:
            return json.load(f)
    return []


def save_leaderboard(board):
    with open(LEADERBOARD_FILE, "w") as f:
        json.dump(board, f, indent=2)


def scramble(word):
    letters = list(word)
    while True:
        random.shuffle(letters)
        scrambled = "".join(letters)
        if scrambled != word:
            return scrambled


def show_leaderboard():
    board = load_leaderboard()
    if not board:
        print("\n  No scores yet — be the first!\n")
        return
    print("\n  ╔══════════════════════════╗")
    print("  ║        LEADERBOARD       ║")
    print("  ╠══════════════════════════╣")
    for i, entry in enumerate(board[:10], 1):
        line = f"  {i:>2}. {entry['name']:<12} {entry['score']:>4} pts"
        print(line)
    print("  ╚══════════════════════════╝\n")


def play():
    print("\n╔══════════════════════════════════╗")
    print("║       WORD SCRAMBLE GAME         ║")
    print("╠══════════════════════════════════╣")
    print("║  Unscramble the word to score!   ║")
    print("║  Commands: hint | skip | quit    ║")
    print("╚══════════════════════════════════╝\n")

    name = input("  Enter your name: ").strip() or "Anonymous"

    pool = WORDS[:]
    random.shuffle(pool)

    score = 0
    round_num = 0
    total_rounds = min(7, len(pool))

    for word, clue in pool[:total_rounds]:
        round_num += 1
        mixed = scramble(word)
        hints_used = 0
        hint_letters = list("_" * len(word))
        revealed = set()
        start = time.time()

        print(f"\n  Round {round_num}/{total_rounds}  |  Score: {score}")
        print(f"  Clue: {clue}")
        print(f"  Scrambled: {mixed.upper()}")

        while True:
            guess = input("  Your guess: ").strip().lower()

            if guess == "quit":
                print(f"\n  Thanks for playing, {name}! Final score: {score}\n")
                _save_score(name, score)
                show_leaderboard()
                return

            if guess == "skip":
                print(f"  Skipped! The word was: {word.upper()}")
                break

            if guess == "hint":
                unrevealed = [i for i in range(len(word)) if i not in revealed]
                if not unrevealed:
                    print("  No more hints available!")
                else:
                    idx = random.choice(unrevealed)
                    revealed.add(idx)
                    hint_letters[idx] = word[idx].upper()
                    hints_used += 1
                    print(f"  Hint: {''.join(hint_letters)}")
                continue

            if guess == word:
                elapsed = time.time() - start
                points = max(10 - hints_used * 3, 1)
                if elapsed < 10:
                    points += 5
                score += points
                print(f"  Correct! +{points} points  (hints used: {hints_used})")
                break
            else:
                print("  Not quite, try again. (hint / skip / quit)")

    print(f"\n  ══════════════════════════════")
    print(f"  Game over! Final score: {score}")
    print(f"  ══════════════════════════════")
    _save_score(name, score)
    show_leaderboard()


def _save_score(name, score):
    board = load_leaderboard()
    board.append({"name": name, "score": score})
    board.sort(key=lambda x: x["score"], reverse=True)
    save_leaderboard(board)


if __name__ == "__main__":
    play()

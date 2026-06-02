# Word Scramble

A word-guessing game where you unscramble a word before the timer runs out. Play in the terminal or in a graphical window.

## How to play

Each round shows you a scrambled word and a clue. Type your answer and press Enter. You have 30 seconds per round across 7 rounds.

| Command / Button | Effect |
|---|---|
| `hint` | Reveals one letter (costs 3 pts) |
| `skip` | Give up on the current word |
| `quit` | End the game and save your score |

**Scoring:** 10 pts for a correct answer, +5 bonus if you answer within 10 seconds, −3 pts per hint used.

## Running the game

**Terminal version**
```bash
python game.py
```

**GUI version** (requires Tkinter, included with most Python installs)
```bash
python gui.py
```

## Requirements

- Python 3.8+
- Tkinter (GUI only — ships with the standard Python installer on Windows and macOS)

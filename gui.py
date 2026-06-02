import random
import time
import json
import os
import tkinter as tk
from tkinter import font as tkfont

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

BG = "#1e1e2e"
SURFACE = "#313244"
ACCENT = "#cba6f7"
GREEN = "#a6e3a1"
RED = "#f38ba8"
YELLOW = "#f9e2af"
TEXT = "#cdd6f4"
SUBTEXT = "#a6adc8"


def load_leaderboard():
    if os.path.exists(LEADERBOARD_FILE):
        with open(LEADERBOARD_FILE) as f:
            return json.load(f)
    return []


def save_score(name, score):
    board = load_leaderboard()
    board.append({"name": name, "score": score})
    board.sort(key=lambda x: x["score"], reverse=True)
    with open(LEADERBOARD_FILE, "w") as f:
        json.dump(board, f, indent=2)


def scramble(word):
    letters = list(word)
    while True:
        random.shuffle(letters)
        if "".join(letters) != word:
            return "".join(letters)


class WordScrambleApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Word Scramble")
        self.resizable(False, False)
        self.configure(bg=BG)
        self._center(560, 520)

        self.player_name = ""
        self.score = 0
        self.round_num = 0
        self.total_rounds = 7
        self.pool = []
        self.current_word = ""
        self.current_clue = ""
        self.hints_used = 0
        self.revealed = set()
        self.round_start = 0
        self._timer_job = None

        self._show_name_screen()

    def _center(self, w, h):
        self.update_idletasks()
        x = (self.winfo_screenwidth() - w) // 2
        y = (self.winfo_screenheight() - h) // 2
        self.geometry(f"{w}x{h}+{x}+{y}")

    def _clear(self):
        for widget in self.winfo_children():
            widget.destroy()
        if self._timer_job:
            self.after_cancel(self._timer_job)
            self._timer_job = None

    # ── Name screen ──────────────────────────────────────────────────────────

    def _show_name_screen(self):
        self._clear()
        f = tk.Frame(self, bg=BG)
        f.pack(expand=True)

        tk.Label(f, text="WORD", font=("Courier", 48, "bold"), bg=BG, fg=ACCENT).pack()
        tk.Label(f, text="SCRAMBLE", font=("Courier", 48, "bold"), bg=BG, fg=TEXT).pack()
        tk.Label(f, text="unscramble the word before time runs out",
                 font=("Courier", 11), bg=BG, fg=SUBTEXT).pack(pady=(4, 24))

        tk.Label(f, text="Your name", font=("Courier", 12), bg=BG, fg=SUBTEXT).pack()
        self._name_var = tk.StringVar()
        entry = tk.Entry(f, textvariable=self._name_var, font=("Courier", 14),
                         bg=SURFACE, fg=TEXT, insertbackground=TEXT,
                         relief="flat", width=20, justify="center")
        entry.pack(ipady=6, pady=(4, 20))
        entry.focus()
        entry.bind("<Return>", lambda _: self._start_game())

        self._make_btn(f, "START GAME", self._start_game, ACCENT).pack(ipadx=20, ipady=8)

        tk.Label(f, text="", bg=BG).pack(pady=6)
        self._make_btn(f, "Leaderboard", self._show_leaderboard, SUBTEXT,
                       font_size=10).pack()

    # ── Game screen ───────────────────────────────────────────────────────────

    def _start_game(self):
        name = self._name_var.get().strip()
        self.player_name = name if name else "Anonymous"
        self.score = 0
        self.round_num = 0
        pool = WORDS[:]
        random.shuffle(pool)
        self.pool = pool[:self.total_rounds]
        self._next_round()

    def _next_round(self):
        if self.round_num >= self.total_rounds:
            self._show_end_screen()
            return

        word, clue = self.pool[self.round_num]
        self.round_num += 1
        self.current_word = word
        self.current_clue = clue
        self.hints_used = 0
        self.revealed = set()
        self.round_start = time.time()
        self._show_game_screen()

    def _show_game_screen(self):
        self._clear()

        root = tk.Frame(self, bg=BG)
        root.pack(fill="both", expand=True, padx=30, pady=20)

        # Top bar
        top = tk.Frame(root, bg=BG)
        top.pack(fill="x")
        self._round_lbl = tk.Label(top, text=f"Round {self.round_num}/{self.total_rounds}",
                                   font=("Courier", 11), bg=BG, fg=SUBTEXT)
        self._round_lbl.pack(side="left")
        self._score_lbl = tk.Label(top, text=f"Score: {self.score}",
                                   font=("Courier", 11, "bold"), bg=BG, fg=ACCENT)
        self._score_lbl.pack(side="right")

        # Timer bar
        self._timer_canvas = tk.Canvas(root, height=6, bg=SURFACE,
                                       highlightthickness=0, bd=0)
        self._timer_canvas.pack(fill="x", pady=(8, 0))
        self._timer_bar = self._timer_canvas.create_rectangle(
            0, 0, 500, 6, fill=GREEN, outline="")
        self._timer_limit = 30
        self._tick_timer()

        # Clue
        tk.Label(root, text=f'"{self.current_clue}"',
                 font=("Courier", 12, "italic"), bg=BG, fg=SUBTEXT,
                 wraplength=480).pack(pady=(20, 4))

        # Scrambled word
        mixed = scramble(self.current_word)
        tk.Label(root, text="  ".join(mixed.upper()),
                 font=("Courier", 42, "bold"), bg=BG, fg=ACCENT).pack(pady=(4, 0))

        # Hint display
        self._hint_var = tk.StringVar(value="_ " * len(self.current_word))
        tk.Label(root, textvariable=self._hint_var,
                 font=("Courier", 18), bg=BG, fg=YELLOW).pack(pady=(6, 0))

        # Feedback label
        self._feedback_var = tk.StringVar()
        self._feedback_lbl = tk.Label(root, textvariable=self._feedback_var,
                                      font=("Courier", 12), bg=BG, fg=GREEN)
        self._feedback_lbl.pack(pady=(6, 0))

        # Input
        self._guess_var = tk.StringVar()
        entry = tk.Entry(root, textvariable=self._guess_var, font=("Courier", 16),
                         bg=SURFACE, fg=TEXT, insertbackground=TEXT,
                         relief="flat", width=22, justify="center")
        entry.pack(ipady=8, pady=(12, 4))
        entry.focus()
        entry.bind("<Return>", lambda _: self._submit_guess())
        self._guess_entry = entry

        # Buttons
        btns = tk.Frame(root, bg=BG)
        btns.pack(pady=8)
        self._make_btn(btns, "GUESS", self._submit_guess, GREEN).pack(
            side="left", ipadx=12, ipady=6, padx=6)
        self._make_btn(btns, "HINT", self._use_hint, YELLOW).pack(
            side="left", ipadx=12, ipady=6, padx=6)
        self._make_btn(btns, "SKIP", self._skip, SUBTEXT).pack(
            side="left", ipadx=12, ipady=6, padx=6)

    def _tick_timer(self):
        elapsed = time.time() - self.round_start
        remaining = max(0, self._timer_limit - elapsed)
        frac = remaining / self._timer_limit
        w = self._timer_canvas.winfo_width() or 500
        color = GREEN if frac > 0.5 else YELLOW if frac > 0.25 else RED
        self._timer_canvas.coords(self._timer_bar, 0, 0, w * frac, 6)
        self._timer_canvas.itemconfig(self._timer_bar, fill=color)
        if remaining <= 0:
            self._time_up()
        else:
            self._timer_job = self.after(50, self._tick_timer)

    def _time_up(self):
        self._feedback_var.set(f"Time's up! The word was: {self.current_word.upper()}")
        self._feedback_lbl.config(fg=RED)
        self._guess_entry.config(state="disabled")
        self.after(2000, self._next_round)

    def _submit_guess(self):
        guess = self._guess_var.get().strip().lower()
        self._guess_var.set("")
        if not guess:
            return
        if guess == self.current_word:
            elapsed = time.time() - self.round_start
            points = max(10 - self.hints_used * 3, 1)
            if elapsed < 10:
                points += 5
            self.score += points
            self._feedback_var.set(f"Correct! +{points} points")
            self._feedback_lbl.config(fg=GREEN)
            self._score_lbl.config(text=f"Score: {self.score}")
            self._guess_entry.config(state="disabled")
            self.after(1400, self._next_round)
        else:
            self._feedback_var.set("Not quite — try again!")
            self._feedback_lbl.config(fg=RED)
            self._shake(self._guess_entry)

    def _use_hint(self):
        word = self.current_word
        unrevealed = [i for i in range(len(word)) if i not in self.revealed]
        if not unrevealed:
            self._feedback_var.set("No more hints!")
            return
        idx = random.choice(unrevealed)
        self.revealed.add(idx)
        self.hints_used += 1
        hint = ["_"] * len(word)
        for r in self.revealed:
            hint[r] = word[r].upper()
        self._hint_var.set(" ".join(hint))
        self._feedback_var.set(f"Hint used ({self.hints_used}) — −3 pts per hint")
        self._feedback_lbl.config(fg=YELLOW)

    def _skip(self):
        self._feedback_var.set(f"Skipped! Answer: {self.current_word.upper()}")
        self._feedback_lbl.config(fg=SUBTEXT)
        self._guess_entry.config(state="disabled")
        self.after(1600, self._next_round)

    def _shake(self, widget):
        orig_x = widget.winfo_x()
        orig_y = widget.winfo_y()
        for i, dx in enumerate([6, -6, 4, -4, 2, -2, 0]):
            self.after(i * 30, lambda d=dx: widget.place_configure(x=orig_x + d)
                       if widget.winfo_manager() == "place" else None)

    # ── End screen ────────────────────────────────────────────────────────────

    def _show_end_screen(self):
        self._clear()
        save_score(self.player_name, self.score)
        board = load_leaderboard()
        rank = next((i + 1 for i, e in enumerate(board)
                     if e["name"] == self.player_name and e["score"] == self.score), "?")

        f = tk.Frame(self, bg=BG)
        f.pack(expand=True)

        tk.Label(f, text="GAME OVER", font=("Courier", 32, "bold"),
                 bg=BG, fg=ACCENT).pack(pady=(0, 4))
        tk.Label(f, text=f"{self.player_name}",
                 font=("Courier", 14), bg=BG, fg=SUBTEXT).pack()
        tk.Label(f, text=f"{self.score} pts",
                 font=("Courier", 48, "bold"), bg=BG, fg=TEXT).pack(pady=4)
        tk.Label(f, text=f"Rank #{rank} on the leaderboard",
                 font=("Courier", 11), bg=BG, fg=YELLOW).pack(pady=(0, 20))

        self._make_btn(f, "PLAY AGAIN", self._show_name_screen, GREEN).pack(
            ipadx=16, ipady=8, pady=4)
        self._make_btn(f, "Leaderboard", self._show_leaderboard, SUBTEXT,
                       font_size=10).pack(pady=4)

    # ── Leaderboard screen ────────────────────────────────────────────────────

    def _show_leaderboard(self):
        self._clear()
        board = load_leaderboard()

        f = tk.Frame(self, bg=BG)
        f.pack(expand=True, fill="both", padx=40, pady=30)

        tk.Label(f, text="LEADERBOARD", font=("Courier", 26, "bold"),
                 bg=BG, fg=ACCENT).pack(pady=(0, 16))

        if not board:
            tk.Label(f, text="No scores yet — play a game!",
                     font=("Courier", 12), bg=BG, fg=SUBTEXT).pack()
        else:
            for i, entry in enumerate(board[:10], 1):
                row = tk.Frame(f, bg=SURFACE if i % 2 == 0 else BG)
                row.pack(fill="x", pady=1)
                medal = ["🥇", "🥈", "🥉"][i - 1] if i <= 3 else f" {i}."
                tk.Label(row, text=medal, font=("Courier", 13),
                         bg=row["bg"], fg=TEXT, width=4).pack(side="left", padx=6)
                tk.Label(row, text=entry["name"], font=("Courier", 13),
                         bg=row["bg"], fg=TEXT, width=14, anchor="w").pack(side="left")
                tk.Label(row, text=f"{entry['score']} pts", font=("Courier", 13, "bold"),
                         bg=row["bg"], fg=ACCENT).pack(side="right", padx=10)

        tk.Label(f, bg=BG).pack(pady=8)
        self._make_btn(f, "← Back", self._show_name_screen, SUBTEXT,
                       font_size=10).pack()

    # ── Helpers ───────────────────────────────────────────────────────────────

    def _make_btn(self, parent, text, command, color, font_size=12):
        return tk.Button(
            parent, text=text, command=command,
            font=("Courier", font_size, "bold"),
            bg=SURFACE, fg=color, activebackground=BG, activeforeground=color,
            relief="flat", cursor="hand2", bd=0,
        )


if __name__ == "__main__":
    app = WordScrambleApp()
    app.mainloop()

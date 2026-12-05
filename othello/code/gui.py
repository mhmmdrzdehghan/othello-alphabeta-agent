"""Othello GUI — student vs student only."""

import random
import threading
import time
import tkinter as tk
from concurrent.futures import ThreadPoolExecutor, TimeoutError as FuturesTimeout
from tkinter import messagebox

from board import EMPTY, P1, P2, SIZE, Board
from players import load_players


TIME_LIMIT = 4.0  # seconds per move
BG = "#1a2a22"
FRAME = "#0d5c3d"
EMPTY_C = "#0a3d28"
P1_C = "#1a1a1a"       # black
P2_C = "#f2f2f0"       # white
HINT = "#3d9e6f"
LAST = "#f0c040"
FLIP = "#7ec8ff"
TEXT = "#e8f0ea"
MUTED = "#8aab98"
CELL = 56
PAD = 12


class OthelloApp:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("Othello Arena — Student vs Student")
        self.root.configure(bg=BG)
        self.root.resizable(False, False)

        self.board = Board()
        self.ais = {P1: None, P2: None}
        self.busy = False
        self.last_move = None
        self.last_flips = []
        self._think_start = None
        self._timer_job = None
        self.last_think_s = 0.0

        self._build()
        self._redraw()

    def _build(self):
        top = tk.Frame(self.root, bg=BG, padx=16, pady=12)
        top.pack(fill="x")

        tk.Label(top, text="Othello Arena", font=("Georgia", 22),
                 fg=TEXT, bg=BG).pack()
        tk.Label(top, text="Student vs Student  ·  player1.py (black) vs player2.py (white)",
                 font=("Segoe UI", 10), fg=MUTED, bg=BG).pack()

        pick = tk.Frame(self.root, bg=BG, padx=16, pady=8)
        pick.pack()

        self.name_lbl = {}
        self.name_lbl[P1] = tk.Label(pick, text="Player 1", font=("Segoe UI", 12, "bold"),
                                     fg="#c8c8c8", bg=BG, width=18)
        self.name_lbl[P1].grid(row=0, column=0, padx=12)
        tk.Label(pick, text="vs", font=("Georgia", 14), fg=TEXT, bg=BG).grid(row=0, column=1)
        self.name_lbl[P2] = tk.Label(pick, text="Player 2", font=("Segoe UI", 12, "bold"),
                                     fg=P2_C, bg=BG, width=18)
        self.name_lbl[P2].grid(row=0, column=2, padx=12)

        tk.Button(pick, text="New Match", command=self.new_game,
                  font=("Segoe UI", 11, "bold"), bg="#2e8b57", fg=TEXT,
                  relief="flat", padx=14, pady=6).grid(row=0, column=3, padx=20)

        self.score_lbl = tk.Label(self.root, text="Black 2 – 2 White",
                                  font=("Segoe UI", 13), fg=TEXT, bg=BG)
        self.score_lbl.pack()

        w = SIZE * CELL + 2 * PAD
        h = SIZE * CELL + 2 * PAD
        self.canvas = tk.Canvas(self.root, width=w, height=h, bg=FRAME,
                                highlightthickness=0)
        self.canvas.pack(padx=16, pady=8)

        self.timer_lbl = tk.Label(self.root, text=f"Move timer  0.00s / {TIME_LIMIT:.0f}s",
                                  font=("Consolas", 18, "bold"),
                                  fg="#f0c040", bg=BG)
        self.timer_lbl.pack()

        self.status = tk.Label(self.root, text="", font=("Segoe UI", 12),
                               fg=TEXT, bg=BG, pady=8)
        self.status.pack()

    def _start_timer(self):
        self._think_start = time.perf_counter()
        self._tick_timer()

    def _stop_timer(self):
        if self._timer_job is not None:
            self.root.after_cancel(self._timer_job)
            self._timer_job = None
        if self._think_start is not None:
            self.last_think_s = time.perf_counter() - self._think_start
            self._think_start = None
            self.timer_lbl.config(
                text=f"Move timer  {self.last_think_s:.2f}s / {TIME_LIMIT:.0f}s")
        return self.last_think_s

    def _tick_timer(self):
        if self._think_start is None:
            return
        elapsed = time.perf_counter() - self._think_start
        left = max(0.0, TIME_LIMIT - elapsed)
        self.timer_lbl.config(
            text=f"Move timer  {elapsed:.2f}s / {TIME_LIMIT:.0f}s  ({left:.2f}s left)")
        if elapsed >= TIME_LIMIT:
            return
        self._timer_job = self.root.after(50, self._tick_timer)

    def new_game(self):
        self.board = Board()
        self.last_move = None
        self.last_flips = []
        self.last_think_s = 0.0
        self.timer_lbl.config(text=f"Move timer  0.00s / {TIME_LIMIT:.0f}s")
        try:
            a, b = load_players()
            self.ais = {P1: a, P2: b}
        except Exception as e:
            messagebox.showerror("Load error", str(e))
            return
        self.name_lbl[P1].config(text=self.ais[P1].name)
        self.name_lbl[P2].config(text=self.ais[P2].name)
        self.busy = False
        self._redraw()
        self.root.after(200, self._maybe_ai)

    def _play(self, move):
        # record flips before applying
        r, c = move
        player = self.board.turn
        self.last_flips = self.board._flips(r, c, player)
        self.last_move = (r, c)
        self.board.move(move)
        self._redraw()
        if self.board.game_over():
            self._finish()
        else:
            # pause so last-move / flips are visible before the next think
            self.root.after(1200, self._maybe_ai)

    def _maybe_ai(self):
        if self.board.game_over() or self.busy:
            return
        # if current player has no moves, rules already handled in board.move;
        # but if somehow stuck, finish
        legal = self.board.legal_moves()
        if not legal:
            self.board._finish()
            self._redraw()
            self._finish()
            return

        ai = self.ais[self.board.turn]
        self.busy = True
        self.status.config(text=f"{ai.name} thinking… (max {TIME_LIMIT:.0f}s)")
        self._start_timer()

        board_snap = self.board.copy()

        def think():
            timed_out = False
            pool = ThreadPoolExecutor(max_workers=1)
            fut = pool.submit(ai.choose_move, board_snap, list(legal))
            try:
                move = fut.result(timeout=TIME_LIMIT)
            except FuturesTimeout:
                timed_out = True
                move = random.choice(legal)
            finally:
                pool.shutdown(wait=False, cancel_futures=True)
            self.root.after(0, lambda: self._ai_done(move, ai.name, timed_out))

        threading.Thread(target=think, daemon=True).start()

    def _ai_done(self, move, name, timed_out=False):
        secs = self._stop_timer()
        self.busy = False
        # normalize int → tuple
        if isinstance(move, int):
            move = divmod(move, SIZE)
        move = tuple(move)
        if move not in self.board.legal_moves():
            messagebox.showerror("AI error", f"{name} illegal move: {move}")
            return
        if timed_out:
            self.status.config(
                text=f"{name} TIMEOUT ({TIME_LIMIT:.0f}s) — random move {move}",
                fg="#ff6b6b")
        else:
            self.status.config(text=f"{name} played {move} in {secs:.2f}s", fg=TEXT)
        self._play(move)

    def _finish(self):
        b, w = self.board.score()
        n1, n2 = self.ais[P1].name, self.ais[P2].name
        if self.board.winner == P1:
            msg = f"{n1} wins  {b} – {w}"
        elif self.board.winner == P2:
            msg = f"{n2} wins  {b} – {w}"
        else:
            msg = f"Draw  {b} – {w}"
        self.status.config(text=msg, fg="#f0c040")
        self.root.after(400, lambda: messagebox.showinfo("Game over", msg))

    def _redraw(self):
        self.canvas.delete("all")
        legal = set(self.board.legal_moves()) if not self.board.game_over() else set()
        flip_set = set(self.last_flips)

        for r in range(SIZE):
            for c in range(SIZE):
                x0 = PAD + c * CELL
                y0 = PAD + r * CELL
                x1, y1 = x0 + CELL, y0 + CELL
                self.canvas.create_rectangle(x0, y0, x1, y1, fill=FRAME, outline="#08402c", width=1)

                piece = self.board.grid[r][c]
                m = 6
                if piece == EMPTY:
                    if (r, c) in legal:
                        self.canvas.create_oval(
                            x0 + CELL // 2 - 6, y0 + CELL // 2 - 6,
                            x0 + CELL // 2 + 6, y0 + CELL // 2 + 6,
                            fill=HINT, outline="",
                        )
                    continue

                color = P1_C if piece == P1 else P2_C
                outline = LAST if (r, c) == self.last_move else (
                    FLIP if (r, c) in flip_set else "#222")
                width = 3 if (r, c) == self.last_move or (r, c) in flip_set else 1
                self.canvas.create_oval(
                    x0 + m, y0 + m, x1 - m, y1 - m,
                    fill=color, outline=outline, width=width,
                )

        black, white = self.board.score()
        self.score_lbl.config(text=f"Black {black}  –  {white} White")

    def run(self):
        self.new_game()
        self.root.mainloop()

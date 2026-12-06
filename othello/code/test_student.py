"""Dev-only checks (not part of the submission). Run from this folder."""
import random, sys, time
sys.path.insert(0, "students")
from board import Board
from students import student_ai
from students.student_ai import StudentAI

def random_positions(n, seed=0):
    rnd = random.Random(seed)
    out = []
    while len(out) < n:
        b = Board()
        for _ in range(rnd.randint(0, 40)):
            ms = b.legal_moves()
            if not ms: break
            b.move(rnd.choice(ms))
        if not b.game_over():
            out.append(b)
    return out

def test_equivalence(n=60):
    for b in random_positions(n):
        ms = b.legal_moves()
        ai = StudentAI(b.turn)
        a = ai.minimax_move(b.copy(), ms)
        c = ai.alpha_beta_move(b.copy(), ms)
        assert a == c, (b.grid, a, c)
    print(f"equivalence OK ({n} positions, depth {student_ai.MAX_DEPTH})")

def play_game():
    ais = {1: StudentAI(1), 2: StudentAI(2)}
    b, worst = Board(), 0.0
    while not b.game_over():
        ms = b.legal_moves()
        t = time.time()
        m = ais[b.turn].choose_move(b.copy(), ms)
        worst = max(worst, time.time() - t)
        assert m in ms
        b.move(m)
    print("game done, score", b.score(), "winner", b.winner, f"worst move {worst:.2f}s")
    assert worst < 4

if __name__ == "__main__":
    test_equivalence()
    play_game()

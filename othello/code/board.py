"""Othello (Reversi) — 8×8. Disc colors: 1 black, 2 white."""

SIZE = 8
EMPTY, P1, P2 = 0, 1, 2  # P1 = black (moves first), P2 = white
DIRS = [(-1, -1), (-1, 0), (-1, 1), (0, -1), (0, 1), (1, -1), (1, 0), (1, 1)]


class Board:
    def __init__(self):
        self.grid = [[EMPTY] * SIZE for _ in range(SIZE)]
        mid = SIZE // 2
        self.grid[mid - 1][mid - 1] = P2
        self.grid[mid - 1][mid] = P1
        self.grid[mid][mid - 1] = P1
        self.grid[mid][mid] = P2
        self.turn = P1
        self.winner = None  # P1, P2, 'draw', or None

    def copy(self):
        b = Board.__new__(Board)
        b.grid = [row[:] for row in self.grid]
        b.turn = self.turn
        b.winner = self.winner
        return b

    def legal_moves(self, player=None):
        player = self.turn if player is None else player
        if self.game_over():
            return []
        return [(r, c) for r in range(SIZE) for c in range(SIZE)
                if self.grid[r][c] == EMPTY and self._flips(r, c, player)]

    def game_over(self):
        return self.winner is not None

    def score(self):
        b = sum(row.count(P1) for row in self.grid)
        w = sum(row.count(P2) for row in self.grid)
        return b, w

    def move(self, pos):
        """Play at (row, col). Accepts (r, c) or a flat index 0..63."""
        if isinstance(pos, int):
            r, c = divmod(pos, SIZE)
        else:
            r, c = pos
        if (r, c) not in self.legal_moves():
            raise ValueError(f"illegal move {(r, c)}")

        player = self.turn
        opp = P2 if player == P1 else P1
        self.grid[r][c] = player
        for fr, fc in self._flips(r, c, player):
            self.grid[fr][fc] = player

        # next turn: opponent if they can move, else same player, else end
        if self.legal_moves(opp):
            self.turn = opp
        elif self.legal_moves(player):
            self.turn = player  # opponent must pass
        else:
            self._finish()

    def evaluate(self, player):
        opp = P2 if player == P1 else P1
        if self.winner == player:
            return 10000
        if self.winner == opp:
            return -10000
        if self.winner == "draw":
            return 0

        mine = sum(row.count(player) for row in self.grid)
        theirs = sum(row.count(opp) for row in self.grid)
        score = mine - theirs

        # corners are very valuable
        corners = [(0, 0), (0, SIZE - 1), (SIZE - 1, 0), (SIZE - 1, SIZE - 1)]
        for r, c in corners:
            if self.grid[r][c] == player:
                score += 25
            elif self.grid[r][c] == opp:
                score -= 25

        # mobility
        score += 2 * (len(self.legal_moves(player)) - len(self.legal_moves(opp)))
        return score

    def _flips(self, row, col, player):
        opp = P2 if player == P1 else P1
        out = []
        for dr, dc in DIRS:
            path = []
            r, c = row + dr, col + dc
            while 0 <= r < SIZE and 0 <= c < SIZE and self.grid[r][c] == opp:
                path.append((r, c))
                r += dr
                c += dc
            if path and 0 <= r < SIZE and 0 <= c < SIZE and self.grid[r][c] == player:
                out.extend(path)
        return out

    def _finish(self):
        b, w = self.score()
        if b > w:
            self.winner = P1
        elif w > b:
            self.winner = P2
        else:
            self.winner = "draw"

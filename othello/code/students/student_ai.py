import time

from base_ai import BaseAI
from board import Board

TIME_BUDGET = 3.0   # seconds (hard limit is 4)
MAX_DEPTH = 6
FIXED_DEPTH = 4     # depth used by minimax_move / alphabeta_move


class _Timeout(Exception):
    pass

# ---------------------------------------------------------------- Minimax
def minimax(board: Board, depth: int, me: int) -> int:
    pass

def minimax_move(board: Board, legal_moves: list, me: int, depth: int = FIXED_DEPTH):
    pass

# ---------------------------------------------------------------- Alpha-Beta
def alphabeta(board: Board, depth: int, alpha, beta, me: int, deadline=None) -> int:
    pass


def alphabeta_move(board: Board, legal_moves: list, me: int,depth: int = FIXED_DEPTH, deadline=None):
    pass
    


# ---------------------------------------------------------------- Agent
class StudentAI(BaseAI):
    def __init__(self, player_id: int):
        super().__init__(player_id)  
        self.name = "TeamName"

    def choose_move(self, board: Board, legal_moves: list):
        if len(legal_moves) == 1:
            return legal_moves[0]
        deadline = time.time() + TIME_BUDGET
        best = legal_moves[0]
        for depth in range(1, MAX_DEPTH + 1):
            try:
                best = alphabeta_move(board, legal_moves, self.player_id,
                                      depth, deadline)
            except _Timeout:
                break
        return best

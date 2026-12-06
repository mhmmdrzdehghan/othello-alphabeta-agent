from base_ai import BaseAI
from board import Board

MAX_DEPTH = 4  


class StudentAI(BaseAI):
    def __init__(self, player_id: int):
        super().__init__(player_id) #1:black, 2:white
        self.name = "Karaj Kids"
        # team members: Donya Baghi, Mohammadreza Dehghan, Sobhan Kianfar

    def choose_move(self, board:Board, legal_moves:list):
        return self.alpha_beta_move(board, legal_moves)

    # ------------------------------------------------------------ minimax
    def minimax_move(self, board:Board, legal_moves:list):
        opt_move = legal_moves[0]
        maximum = -float("inf")
        for pos in legal_moves:
            bord = board.copy()
            bord.move(pos)
            value = self.search(bord, bord.legal_moves(), 1)
            if value > maximum:
                maximum = value
                opt_move = pos
        return opt_move

    def search(self, board:Board, legal_moves:list, depth=1):
        if board.game_over():
            return board.evaluate(self.player_id)

        elif depth < MAX_DEPTH and legal_moves:
            if board.turn == self.player_id:
                maximum = -float("inf")
                for pos in legal_moves:
                    bord = board.copy()
                    bord.move(pos)
                    maximum = max(maximum, self.search(bord, bord.legal_moves(), depth+1))
                return maximum

            else:
                minimum = float("inf")
                for pos in legal_moves:
                    bord = board.copy()
                    bord.move(pos)
                    minimum = min(minimum, self.search(bord, bord.legal_moves(), depth+1))
                return minimum

        else:
            return board.evaluate(self.player_id)

    # ---------------------------------------------------------- alpha-beta
    def alpha_beta_move(self, board:Board, legal_moves:list):
        opt_move = legal_moves[0]
        maximum = -float("inf")
        alpha = -float("inf")
        beta = float("inf")
        for pos in legal_moves:
            bord = board.copy()
            bord.move(pos)
            value = self.alpha_beta(bord, bord.legal_moves(), 1, alpha, beta)
            if value > maximum:
                maximum = value
                opt_move = pos
            alpha = max(alpha, maximum)
        return opt_move

    def alpha_beta(self, board:Board, legal_moves:list, depth, alpha, beta):
        if board.game_over():
            return board.evaluate(self.player_id)

        elif depth < MAX_DEPTH and legal_moves:
            if board.turn == self.player_id:
                maximum = -float("inf")
                for pos in legal_moves:
                    bord = board.copy()
                    bord.move(pos)
                    maximum = max(maximum, self.alpha_beta(bord, bord.legal_moves(), depth+1, alpha, beta))
                    alpha = max(alpha, maximum)
                    if alpha >= beta:
                        break
                return maximum

            else:
                minimum = float("inf")
                for pos in legal_moves:
                    bord = board.copy()
                    bord.move(pos)
                    minimum = min(minimum, self.alpha_beta(bord, bord.legal_moves(), depth+1, alpha, beta))
                    beta = min(beta, minimum)
                    if alpha >= beta:
                        break
                return minimum

        else:
            return board.evaluate(self.player_id)

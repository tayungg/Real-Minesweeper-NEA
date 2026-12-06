# no guessing mode: keeps regenerating until the solver can finish without a guess
from board import Board, BoardState
from csp_solver import find_move, make_move

MAX_ATTEMPTS = 100


def generate(width, height, mine_count, x, y):

    # try up to MAX_ATTEMPTS random boards, return the first one the solver can clear
    for _ in range(MAX_ATTEMPTS):

        board = Board(width, height, mine_count)

        # simulate the first click, giving it the bigger safe opening
        board.check_firstclick(x, y, safe_area=True)

        # remember the post-first-click state, then solve on the same board.
        # restoring is much cheaper than deepcopy-ing the whole grid each try
        snapshot = board.snapshot()

        # try to solve the rest without guessing
        while board.state == BoardState.PLAYING:
            move = find_move(board)
            if move is None or move[0] == "guess":
                break  # dead end, roll a new board
            make_move(board, move)

        solved = board.state == BoardState.WON
        board.restore(snapshot)

        # if the solver managed to win without guessing, hand back the board
        if solved:
            return board

    # no valid board found, let the game screen show a message and retry
    raise ValueError("Could not generate a no-guessing board, try again")

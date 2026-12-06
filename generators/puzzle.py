# puzzle mode: small solvable boards that start partway through a game
from board import BoardState
from csp_solver import find_move
from generators.no_guessing import generate as generate_no_guessing

PUZZLE_MAX = 8       # puzzles are small on purpose, so they feel like snippets
PUZZLE_EXTRA_MOVES = 2


def generate(width, height, mine_count, x, y):
    # cap the size and pick a mine density that stays solvable
    w = min(width, PUZZLE_MAX)
    h = min(height, PUZZLE_MAX)
    mines = max(5, (w * h) // 6)

    # the click came from the full-size preview board, so clamp it
    sx = min(max(0, x), w - 1)
    sy = min(max(0, y), h - 1)

    board = generate_no_guessing(w, h, mines, sx, sy)

    # make a couple of solver-safe moves so the player starts mid-puzzle
    for _ in range(PUZZLE_EXTRA_MOVES):
        if board.state != BoardState.PLAYING:
            break
        move = find_move(board)
        if move is None or move[0] != "safe":
            break
        board.reveal_check(move[1], move[2])

    return board

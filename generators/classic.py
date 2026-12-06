# classic mode: random mines, standard rules
from board import Board


def generate(width, height, mine_count, x, y):
    # only the clicked cell is protected here, matching traditional minesweeper
    board = Board(width, height, mine_count)
    board.generate_board(x, y)
    board.reveal_check(x, y)
    board.firstClick = False
    return board

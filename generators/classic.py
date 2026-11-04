from board import Board


def generate(width, height, mine_count, x, y):
    board = Board(width, height, mine_count)
    board.generate_board(x, y)
    board.reveal_check(x, y)
    board.firstClick = False
    return board

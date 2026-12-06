# practice mode: same as classic but with the bigger safe opening
#currently placeholder rn
from board import Board


def generate(width, height, mine_count, x, y):
    # 3x3 safe opening makes it easier to get going while learning
    board = Board(width, height, mine_count)
    board.generate_board(x, y, safe_area=True)
    board.reveal_check(x, y)
    board.firstClick = False
    return board

# generators
from board import Board

def generate(width, height, mine_count):
    board = Board(width, height, mine_count)
    board.generate_board()
    return board



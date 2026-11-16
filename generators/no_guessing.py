from copy import deepcopy

from board import Board, BoardState
from csp_solver import find_move, make_move


def generate(width, height, mine_count, x, y):

    for i in range(100):

        # Create a random board
        board = Board(width, height, mine_count)

        # Simulate the first click
        board.check_firstclick(x, y)

        # Copy the board AFTER the first click
        test_copy = deepcopy(board)

        # Try to solve the rest without guessing
        while test_copy.state == BoardState.PLAYING:

            move = find_move(test_copy)

            if move is None or move[0] == "guess":
                break

            make_move(test_copy, move)

        # If solver managed to win without guessing,
        # return the original board
        if test_copy.state == BoardState.WON:
            return board

    # Couldn't find one within 100 attempts
    return board


def generate(width, height, mine_count, x, y):
	vesrion = 0
	board = Board(width, height, mine_count)
	board.check_firstclick(x,y)
	original_copy = solvable_copy = test_copy = deepcopy(board)

	while test_copy.state == BoardState.PLAYING:
		move = find_move(test_copy)
		if move		
		

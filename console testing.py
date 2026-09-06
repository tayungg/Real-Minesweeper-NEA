from board import Board, Cell, BoardState
import csp_solver

board = Board(10, 10, 20)
board.generate_board()
board.autostart()  # Automatically reveal the first cell to start the game


import time
fps = 60
delay = 1 / fps

while board.state == BoardState.PLAYING: #solver
    move = csp_solver.find_move(board)
    print("\033[H\033[J", end="")  # clear screen + move cursor to top
    print(board.show_board(), flush=True)

    print(csp_solver.make_move(board, move))
    print(board.state)

    time.sleep(delay)  # Delay to control the speed of the loop
    

if board.state == BoardState.WON:
    print("Won")
if board.state == BoardState.LOST:
    print("Lost")
    

    
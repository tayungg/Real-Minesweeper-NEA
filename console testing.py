# console testing.py
# quick terminal harness: runs the solver over N generated boards and prints stats
from board import Board, BoardState
from generators import classic, no_guessing
from config import GAMEMODES, PRESETS
import csp_solver
import time

# running totals across all test games
won = 0
tries = 0
total_time = 0

# the prompts below expect the enum display names, e.g. "Classic" / "Beginner"
tries = int(input("Number of test: "))
gamemode = input("Game mode (Classic or No Guessing): ")
difficulty = input("Difficulty (Beginner, Intermediate, Expert): ")

generator = GAMEMODES[gamemode]
width, height, mine_count = PRESETS[difficulty]

fps = 60
delay = 1 / fps

for _ in range(tries):
    # generate around (0,0) then let the solver play it out
    board = generator(width, height, mine_count, 0, 0)
    start_time = time.time()
    board.autostart()

    while board.state == BoardState.PLAYING:  # solver
        print(_)
        
        move = csp_solver.find_move(board)
        csp_solver.make_move(board, move)

    end_time = time.time()
    elapsed_time = end_time - start_time
    total_time += elapsed_time

    if board.state == BoardState.WON:
        won += 1
# summary at the end
print(f"Games won: {won}/{tries}")
print(f"Average time: {total_time / tries:.2f} seconds")



# while board.state == BoardState.PLAYING: #solver
#     move = csp_solver.find_move(board)
#     print("\033[H\033[J", end="")  # clear screen + move cursor to top
#     print(board.show_board(), flush=True)

#     print(csp_solver.make_move(board, move))
#     print(board.state)

#     time.sleep(delay)  # Delay to control the speed of the loop
    

# if board.state == BoardState.WON:
#     print("Won")
# if board.state == BoardState.LOST:
#     print("Lost")
    

    
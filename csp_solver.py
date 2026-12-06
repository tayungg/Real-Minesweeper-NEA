#rules for solving
#1. if there are already as many mines as the cell number, remaining hidden neighbours are safe
#2. grouping cells and identifying mines based on conditions of other cells 
#3. subgroups
#4. finding places where mines could be and comparing to remaining mines to identify safe cells
#5. csp 
#6. guessing - 50/50s, calculating probabilities.

#start of solving chain, gathers information
#returns constraints, a list of constraints 
#constraints are tuples of (set of hidden neighbouring cell coords, number of mines remaining) for each revealed cell
import random

# NOTE: solver only does the trivial rules + simple subgroup subtraction for now.
# rules 5 (full csp) and 6 (probabilities) from the list above are still todo.


def build_constraints(board):
    constraints = []
    for row in board.board:
        for cell in row: #iterates through each cell in the baord
            if not cell.revealed or cell.number == 0: #continues if cell has no info, constraint only built out of numbered tiles
                continue 

            num_mines = cell.number
            hidden_cells = set()
            num_flagged = 0

            for nx, ny in board.neighbours(cell.x, cell.y): #for each cell, checks its neighbours to see if they are flagged or hidden
                n_cell = board.cell_at(nx, ny)

                if n_cell.flagged:
                    num_flagged += 1
                elif not n_cell.revealed: #stores the coordinates of hidden neighbours
                    hidden_cells.add((nx, ny))


            if hidden_cells:
                constraints.append((hidden_cells, num_mines - num_flagged)) #adds constraint to list (list of coords of hidden mines, num of mines to be found)
    return constraints 
                


def solve(board):
    # returns a list of moves 
    constraints = build_constraints(board)
    safe_cells = set()
    mine_cells = set()
    changed = True

    while changed:
        changed = False

        #trivial rules , all safe
        for hidden_cells, mines_needed in constraints: #iterates through each constraint
            remaining_cells = hidden_cells - safe_cells - mine_cells #remaining cells is a set with ambiguous cells
            if not remaining_cells: #skips if all cells are known
                continue

            effective_mines = mines_needed - len(hidden_cells & mine_cells) #calculates how many mines are left to find in the remaining cells
            if effective_mines == 0: #if no mines are left to find and there are still safe cells, all remaining cells are safe
                safe_cells |= remaining_cells #adds all remaining cells to safe cells
                changed = True

            elif effective_mines == len(remaining_cells): #if the number of mines left to find is equal to the number of remaining cells, all remaining cells are mines
                mine_cells |= remaining_cells
                changed = True

        #subgroups
        for cells_a, mines_a in constraints: #iterates through each constraint again to check for subgroups
            for cells_b, mines_b in constraints: 
                if cells_a == cells_b or not cells_a < cells_b: #skips if the two constraints are the same or if cells_a is not a subset of cells_b
                    continue

                diff_cells = (cells_b - cells_a) - safe_cells - mine_cells #calculates the difference between the two sets of cells, removing any known safe or mine cells
                if not diff_cells: #skips if there are no remaining ambiguous cells
                    continue

                diff_mines = (mines_b - len(cells_b & mine_cells)) - (mines_a - len(cells_a & mine_cells)) #calculates how many mines are left to find in the difference set
                if diff_mines <= 0: #if there are no mines left to find, all remaining cells are safe
                    safe_cells |= diff_cells
                    changed = True

                elif diff_mines == len(diff_cells): #if the number of mines left to find is equal to the number of remaining cells, all remaining cells are mines
                    mine_cells |= diff_cells
                    changed = True
    return safe_cells, mine_cells


def find_move(board):
    #returns a move, either ("safe" or "mine", x, y) or None if no move is found.
    safe_cells, mine_cells = solve(board)
    if safe_cells:
        x, y = next(iter(safe_cells)) 
        return ("safe", x, y)
    if mine_cells:
        x, y = next(iter(mine_cells))
        return ("mine", x, y)

    #if no certain moves, random guess
    hidden_cells = [
        (cell.x, cell.y)
        for row in board.board for cell in row
        if not cell.revealed and not cell.flagged]
    
    if hidden_cells:
        x, y = random.choice(hidden_cells)
        return ("guess", x, y)
    return None
   


def make_move(board, move):
    #given a move from find_move, updates the board accordingly
    if move is None:
        return
    if board.firstClick: #if first click, generate board and reveal the cell
        return "First click, please generate the board first."
    
    if move[0] == "guess": #guess
        x, y = move[1], move[2]
        board.reveal_check(x, y)
        return (f"Guessed cell at ({x}, {y})")
    elif move[0] == "safe": #reveals safe cell
        x, y = move[1], move[2]
        board.reveal_check(x, y)
        return (f"Revealed cell at ({x}, {y})")
    elif move[0] == "mine":
        x, y = move[1], move[2]
        board.toggle_flag(x, y)
        return (f"Flagged cell at ({x}, {y})")

            




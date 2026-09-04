# solver 
def find_certain_move(board): #returns tuple (move, x, y) 
    for row in board.board:
        for cell in row:
            if not cell.revealed or cell.number == 0:
                continue

            #gets neighbours and filters into flagged and hiddden cells
            neighbours = list(board.neighbours(cell.x, cell.y))
            flagged = [n for n in neighbours if board.cell_at(*n).flagged]
            hidden = [n for n in neighbours
                      if not board.cell_at(*n).revealed and not board.cell_at(*n).flagged]

            if not hidden:
                continue

            if len(flagged) == cell.number:
                # all mines around this cell already flagged, rest are safe
                x, y = hidden[0]
                return ("safe", x, y)

            if len(flagged) + len(hidden) == cell.number:
                # remaining hidden cells must all be mines
                x, y = hidden[0]
                return ("mine", x, y)

    return None
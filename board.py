import random


class Cell:
    # minesweeper cell/tile. dependencies = board class

    def __init__(self, x, y):
        self.x = int(x)
        self.y = int(y)
        self.number = 0
        self.mine = False
        self.revealed = False
        self.flagged = False

    # Keep the original attribute names available to existing callers.
    @property
    def Number(self):
        return self.number

    @Number.setter
    def Number(self, value):
        self.number = value

    @property
    def Mine(self):
        return self.mine

    @Mine.setter
    def Mine(self, value):
        self.mine = value

    @property
    def Revealed(self):
        return self.revealed

    @Revealed.setter
    def Revealed(self, value):
        self.revealed = value

    def analyse(self, board): #assigns number of adjacent mines to the cell
        self.number = sum(
            board.board[ny][nx].mine
            for nx, ny in board.neighbours(self.x, self.y)
        )


class Board:
    #minesweeper board class, dependencies = cell class

    def __init__(self, width, height, mine_count):
        if width <= 0 or height <= 0:
            raise ValueError("Board dimensions must be positive")
        if mine_count < 0 or mine_count > width * height:
            raise ValueError("Invalid number of mines")

        self.width = width
        self.height = height
        self.MineCount = mine_count
        self.board = []
        self.mines = set()
        self.firstClick = True

    def reset(self):
        self.board = []
        self.mines = set()
        self.firstClick = True
        self.generate_board()


    def neighbours(self, x, y): 
        for dy in (-1, 0, 1):
            for dx in (-1, 0, 1):
                if dx == 0 and dy == 0:
                    continue
                nx, ny = x + dx, y + dy
                if 0 <= nx < self.width and 0 <= ny < self.height: #boundary check
                    yield nx, ny 


    def generate_board(self):
        self.board = [[Cell(x, y) 
            for x in range(self.width)]
            for y in range(self.height)]
    
        self.mines = set(random.sample(
                [(x, y) for y in range(self.height) for x in range(self.width)],
                self.MineCount,))
        for x, y in self.mines:
            self.board[y][x].mine = True
        for row in self.board:
            for cell in row:
                cell.analyse(self)


    def cell_at(self, x, y): #returns cell at given coords
        if 0 <= x < self.width and 0 <= y < self.height:
            return self.board[y][x]
        return None


    def reveal(self, x, y): #reveals the cell and recursively reveals adjacent cells if empty
        cell = self.cell_at(x, y)
        if cell is None or cell.revealed or cell.flagged:
            return None
        if cell.mine:
            return cell

        cell.revealed = True
        if cell.number == 0 and not cell.mine:
            for nx, ny in self.neighbours(x, y):
                self.reveal(nx, ny)
        return cell


    def toggle_flag(self, x, y): 
        cell = self.cell_at(x, y)
        if cell is None or cell.revealed:
            return False
        cell.flagged = not cell.flagged
        return cell.flagged


    def show_board(self):
        #prints text representation of board
        for row in self.board:
            print(" ".join(
                "F" if cell.flagged else
                "." if not cell.revealed else
                "M" if cell.mine else str(cell.number)
                for cell in row
            ))


    def is_won(self): #returns true if all safe cells revealed
        for row in self.board:  
            for cell in row:
                if not cell.mine and not cell.revealed:
                    return False
        return True


    def reveal_mines(self): #reveals all mines at gameover
        for row in self.board:
            for cell in row:
                if cell.mine:
                    cell.revealed = True


    def check_firstclick(self, x, y):
        if self.firstClick:
            while self.board[y][x].mine:
                self.generate_board()
            self.reveal(x, y)
        self.firstClick = False

import random
from enum import Enum, auto

class BoardState(Enum):
    PLAYING = auto()
    WON = auto()
    LOST = auto()

class Cell:
    # minesweeper cell/tile. dependencies = board class

    def __init__(self, x, y):
        self.x = int(x)
        self.y = int(y)
        self.number = 0
        self.mine = False
        self.revealed = False
        self.flagged = False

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
        self.state = BoardState.PLAYING
        self.MineCount = mine_count
        self.board = []
        self.mines = set()
        self.firstClick = True
        self.mines_remaining = mine_count

    def reset(self):
        self.state = BoardState.PLAYING
        self.board = []
        self.mines = set()
        self.firstClick = True
        self.mines_remaining = self.MineCount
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

    def reveal_check(self, x, y): #runs reveal and checks if game is won or lost after action
        hit = self.reveal(x,y)
        if hit is not None and hit.mine:
            self.reveal_mines()
            self.state = BoardState.LOST
        elif self.is_won():
            self.state = BoardState.WON
        return hit


    def remaining_mines(self): #returns number of mines remaining to be flagged
        flagged_count = 0
        for row in self.board:
            for cell in row:
                if cell.flagged:
                    flagged_count += 1
        self.mines_remaining = self.MineCount - flagged_count
        if self.mines_remaining < 0:
            self.mines_remaining = 0
        return self.mines_remaining
        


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
            while self.board[y][x].mine or self.board[y][x].number != 0:
                self.generate_board()
            self.reveal_check(x, y)
        self.firstClick = False


    def autostart(self):
        self.check_firstclick(0,0)
        return


    def chord(self, x, y):
        cell = self.cell_at(x, y)
        if cell is None or not cell.revealed or cell.number == 0:
            return

        flagged_count = 0
        for nx, ny in self.neighbours(x, y):
            if self.cell_at(nx, ny).flagged:
                flagged_count += 1

        if flagged_count == cell.number: #reveals all surrounding cells if no. flagged = number of mines around cell
            for nx, ny in self.neighbours(x, y):
                neighbour_cell = self.cell_at(nx, ny)
                if not neighbour_cell.revealed and not neighbour_cell.flagged:
                    self.reveal_check(nx, ny)




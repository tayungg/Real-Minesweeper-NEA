import random
import pygame
import time

class Cell: #Cell class, characteristics + functions 
    def __init__(self, x, y):
        self.x = int(x)
        self.y = int(y)
        self.Number = 0
        self.Mine = False
        self.Revealed = False
        self.flagged = False


    def analyse(self, Board): #Checks and assigns the number of adjacent mines to the tile.
        board = Board.board
        x, y = self.x, self.y
        self.Number = 0

        for dy in (-1,0,1):
            for dx in (-1,0,1):
                if dx == 0 and dy ==0:
                    continue
                nx = x + dx
                ny = y + dy
                
                if 0 <= nx < Board.width and 0 <= ny < Board.height:
                    if board[ny][nx].Mine == True:
                        self.Number += 1

                    



class Board: #Class for board, characteristics + functions
    def __init__(self, x, y, MineCount):
        self.width = x
        self.height = y
        self.MineCount = MineCount
        self.board = []
        self.mines = set()

    #Generates a board, by width then height, randomly places mines, and analyses
    def generate_board(self): 
        for y in range(0, self.height):
            self.board.append([]) #creats rows 
            for x in range(0, self.width):
                cell = Cell(x, y) #creates a cell
                self.board[y].append(cell)

        while len(self.mines) < self.MineCount:
            x, y = random.randint(0, self.width-1), random.randint(0, self.height-1)
            self.mines.add((x, y))
            self.board[y][x].Mine = True

        for ROW in self.board: #checks for number of mines around a thing
            for cell in ROW:
                cell.analyse(self)
            

    #Creates 2D array of board and displays
    def show_board(self, state):
        Layout = []
        temp = []
        for n in range(self.width+1):
            temp.append(str(n))
        for y in range(self.height):
            Layout.append([])
            current = Layout[y]
            row = self.board[y]

            for x in range(self.width):
                cell = row[x]

                if cell.flagged == True:
                    current.append("F")
                elif cell.Revealed == False:
                    current.append(".")
                    #current.append(str(cell.Number))
                elif cell.Revealed == True:
                    if cell.Mine:
                        current.append("M")
                    else:
                        current.append(str(cell.Number))
                
        for i in Layout:
            row = " ".join(i)
            print(row)

    #Reveals a cell and recursively reveals adjacent cells if the tile is 0
    def Reveal(self, x, y):
        cell = self.board[y][x]
        if cell.Revealed or cell.flagged:
            return
        cell.Revealed = True
        if cell.Number != 0 or cell.Mine:
            return
        for dy in (-1,0,1): #iterates through neighbouring cells
            for dx in (-1,0,1):
                if dx == 0 and dy == 0:
                    continue
                nx = x + dx
                ny = y + dy
                if 0 <= nx < self.width and 0 <= ny < self.height: #if the neighbouring cell is in the board, reveals then recursively does the other ones
                    self.Reveal(nx, ny)
                          
                    
            
def UserInput(Board):
    Actions = ["F", "R", "E"]
    X = int(input("X = "))
    Y = int(input("Y = "))
    cell = Board.board[Y][X]
    choice = ""
    while choice not in Actions:
        choice = input("""
F = FLAG
R = REVEAL
E = END
Enter an action """).upper()
        
    if choice == "R":
        Board.Reveal(X,Y)
    if choice == "F":
        if cell.Revealed == False:
            cell.flagged = not cell.flagged
        elif cell.Revealed == True:
            print("You cannot flag a revealed tile!")
    if choice == "E":
        return("LOSS")

    if cell.Mine == True:
        return("LOSS")
    else:
        return
    


def Game():
    # Default board
    board = Board(30, 16, 20)
    
    # x = int(input("Width: "))
    # y = int(input("Height: "))
    # MineCount = int(input("Number of mines: "))

    board.generate_board()
    
    print("=== MINESWEEPER ===")
    print("Remaining mines: ")
    print("Time:    0")
    board.show_board("a")
    result = UserInput(board)
    start_time = time.time()

    while True:
        print("Remaining mines: ")
        elapsed = time.time() - start_time
        print(f"Time: {elapsed:3.0f}")
        
        board.show_board("a")
        result = UserInput(board)
        if result == "LOSS":
            # Reveal all mines
            for row in board.board:
                for cell in row:
                    if cell.Mine:
                        cell.Revealed = True

            board.show_board("a")
            print("Game Over!")
            break
    
    

if __name__ == "__main__":
    Game()
    
    




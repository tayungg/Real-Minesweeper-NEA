import random
import pygame
import time

class Cell: #Cell class, characteristics + functions 
    def __init__(self, x, y):
        self.x = int(x)
        self.y = int(y)
        self.Number = 0
        self.mine = False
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
                    if board[ny][nx].mine == True:
                        self.Number += 1


                    



class Board: #Class for board, characteristics + functions
    def __init__(self, x, y, MineCount):
        if MineCount < 0 or MineCount > x * y:
            raise ValueError("Invalid number of mines")

        self.width = x
        self.height = y
        self.MineCount = MineCount
        self.board = []
        self.mines = set()
        self.board_offsetx = 200
        self.board_offsety = 200
        self.cell_size = 32

        #preloads images
        self.images = {
            "blank": pygame.image.load("assets/blank.png"),
            "flag": pygame.image.load("assets/flag.png"),
            "mine_end": pygame.image.load("assets/mine_end.png"),
            }

        for number in range(9):
            self.images[number] = pygame.image.load(f"assets/{number}.png")

        for key in self.images:
            self.images[key] = pygame.transform.scale(self.images[key], (self.cell_size, self.cell_size))


    #Generates a board, by width then height, randomly places mines, and analyses
    def generate_board(self):
        self.board = []
        self.mines = set()

        for y in range(0, self.height):
            self.board.append([]) #creats rows 
            for x in range(0, self.width):
                cell = Cell(x, y) #creates a cell
                self.board[y].append(cell)

        while len(self.mines) < self.MineCount:
            x, y = random.randint(0, self.width-1), random.randint(0, self.height-1)
            self.mines.add((x, y))
            self.board[y][x].mine = True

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
                    if cell.mine:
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
        if cell.Number != 0 or cell.mine:
            return
        for dy in (-1,0,1): #iterates through neighbouring cells
            for dx in (-1,0,1):
                if dx == 0 and dy == 0:
                    continue
                nx = x + dx
                ny = y + dy
                if 0 <= nx < self.width and 0 <= ny < self.height: #if the neighbouring cell is in the board, reveals then recursively does the other ones
                    self.Reveal(nx, ny)


    def display_board(self, screen, hovered_cell):
        for i in range(len(self.board)):
            for cell in self.board[i]:
                if cell.Revealed:
                    if cell.mine:
                        img = self.images["mine_end"]
                    else:
                        img = self.images[cell.Number]
                elif cell.flagged:
                    img = self.images["flag"]
                elif cell == hovered_cell:
                    img = self.images[0]
                else:
                    img = self.images["blank"]

                screen.blit(img, ((self.board_offsetx + cell.x * (self.cell_size)), (self.board_offsety + (cell.y * self.cell_size))))



    def get_cell(self, pos):
        x = (pos[0] - self.board_offsetx) // self.cell_size
        y = (pos[1] - self.board_offsety) // self.cell_size

        if 0 <= x < self.width and 0 <= y < self.height:
            return self.board[y][x]

        return None

                          
                    
          


def Game():
    # Default board
    board = Board(10, 10, 50)
    
    # x = int(input("Width: "))
    # y = int(input("Height: "))
    # MineCount = int(input("Number of mines: "))

    board.generate_board()
    board.show_board("a")

    return board


pygame.init()
screen = pygame.display.set_mode((1280, 720))
clock = pygame.time.Clock()
running = True

board = Game()




while running:
    leftbutton_up = False
    rightbutton_up = False
    # poll for events
    # pygame.QUIT event means the user clicked X to close your window

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

        if event.type == pygame.MOUSEBUTTONUP:
            posClicked = pygame.mouse.get_pos()
            if event.button == 1:
                leftbutton_up = True
            if event.button == 3:
                rightbutton_up = True

    screen.fill("purple")


           
    if leftbutton_up: #checks for left click release -> reveal
        cell = board.get_cell(posClicked)
        if cell is not None and not cell.flagged and not cell.Revealed:
                board.Reveal(cell.x, cell.y)
  

    hovered_cell = None
    if pygame.mouse.get_pressed()[0]: #checks for holding left click down
        pos = pygame.mouse.get_pos()
        cell = board.get_cell(pos)
        if cell is not None and not cell.Revealed and not cell.flagged:
            hovered_cell = cell


    if rightbutton_up: #checks for right click release -> flag
        cell = board.get_cell(posClicked)
        if cell is not None and not cell.Revealed:
            cell.flagged = not cell.flagged


    board.display_board(screen, hovered_cell)
    pygame.display.flip()
    clock.tick(60)


 
    
    
    
    






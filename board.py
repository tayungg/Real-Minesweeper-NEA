import random


class Cell:
    """A single board cell and its Minesweeper state."""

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

    def analyse(self, board):
        self.number = sum(
            board.board[ny][nx].mine
            for nx, ny in board.neighbours(self.x, self.y)
        )


class Board:
    """Minesweeper board state and rules, with no user-interface dependencies."""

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

    def neighbours(self, x, y):
        for dy in (-1, 0, 1):
            for dx in (-1, 0, 1):
                if dx == 0 and dy == 0:
                    continue
                nx, ny = x + dx, y + dy
                if 0 <= nx < self.width and 0 <= ny < self.height:
                    yield nx, ny

    def generate_board(self):
        self.board = [
            [Cell(x, y) for x in range(self.width)]
            for y in range(self.height)
        ]
        self.mines = set(
            random.sample(
                [(x, y) for y in range(self.height) for x in range(self.width)],
                self.MineCount,
            )
        )
        for x, y in self.mines:
            self.board[y][x].mine = True

        for row in self.board:
            for cell in row:
                cell.analyse(self)

    def cell_at(self, x, y):
        if 0 <= x < self.width and 0 <= y < self.height:
            return self.board[y][x]
        return None

    def reveal(self, x, y):
        cell = self.cell_at(x, y)
        if cell is None or cell.revealed or cell.flagged:
            return None

        cell.revealed = True
        if cell.number == 0 and not cell.mine:
            for nx, ny in self.neighbours(x, y):
                self.reveal(nx, ny)
        return cell

    def Reveal(self, x, y):
        """Compatibility wrapper for the original public method name."""
        return self.reveal(x, y)

    def toggle_flag(self, x, y):
        cell = self.cell_at(x, y)
        if cell is None or cell.revealed:
            return False
        cell.flagged = not cell.flagged
        return cell.flagged

    def show_board(self, state=None):
        """Print a text representation, useful for debugging and the CLI."""
        for row in self.board:
            print(" ".join(
                "F" if cell.flagged else
                "." if not cell.revealed else
                "M" if cell.mine else str(cell.number)
                for cell in row
            ))

# board.py
# core minesweeper logic. no pygame in here so it can run headless for tests
import random
from enum import Enum, auto


class BoardState(Enum):
    # current status of the game, screens/renderer check this
    PLAYING = auto()
    WON = auto()
    LOST = auto()


class Cell:
    # minesweeper cell/tile. dependencies = board class
    __slots__ = ("x", "y", "number", "mine", "revealed", "flagged")

    def __init__(self, x, y):
        # coords kept as ints so hit-testing maths stays clean
        self.x = int(x)
        self.y = int(y)
        self.number = 0  # adjacent mine count, 0 = empty tile
        self.mine = False
        self.revealed = False
        self.flagged = False

    def analyse(self, board):  # assigns number of adjacent mines to the cell
        self.number = sum(
            board.board[ny][nx].mine
            for nx, ny in board.neighbours(self.x, self.y)
        )


class Board:
    # minesweeper board class, dependencies = cell class

    def __init__(self, width, height, mine_count):
        if width <= 0 or height <= 0:
            raise ValueError("Board dimensions must be positive")
        # one cell must stay safe so the first click is always legal
        if mine_count < 0 or mine_count >= width * height:
            raise ValueError("Invalid number of mines")

        self.width = width
        self.height = height
        self.state = BoardState.PLAYING
        self.MineCount = mine_count  # capitalised because older code still reads it
        # grid is indexed [y][x] so rows are easy to loop over
        self.board = [
            [Cell(x, y) for x in range(width)]
            for y in range(height)
        ]
        self.mines = set()
        self.firstClick = True
        self.mines_remaining = mine_count
        self.exploded = None

        # counters kept in sync as cells change, so the hot paths below
        # (win check, mine counter, redraw) never have to scan the whole grid
        self.revealed_safe = 0
        self.safe_cell_count = width * height - mine_count
        self.flagged_count = 0
        # bumped whenever something visible changes; the renderer uses this
        # to cache its scaled panel instead of rebuilding it every frame
        self.version = 0

    # regenerates board
    def reset(self):
        self.state = BoardState.PLAYING
        self.board = [
            [Cell(x, y) for x in range(self.width)]
            for y in range(self.height)
        ]
        self.mines = set()
        self.firstClick = True
        self.mines_remaining = self.MineCount
        self.exploded = None
        self.revealed_safe = 0
        self.flagged_count = 0
        self.version += 1

    # --- history support (practice mode undo/redo) ---
    def snapshot(self):
        #captures changed made 
        return (
            self.state,
            self.firstClick,
            self.exploded,
            [[cell.revealed for cell in row] for row in self.board],
            [[cell.flagged for cell in row] for row in self.board],
        )

    def restore(self, snapshot):
        """Restore a snapshot taken by snapshot()."""
        # unpack the tuple back into board fields, then recount the counters
        state, first_click, exploded, revealed, flagged = snapshot
        self.state = state
        self.firstClick = first_click
        self.exploded = exploded
        self.revealed_safe = 0
        self.flagged_count = 0
        for y, row in enumerate(self.board):
            for x, cell in enumerate(row):
                cell.revealed = revealed[y][x]
                cell.flagged = flagged[y][x]
                if cell.revealed and not cell.mine:
                    self.revealed_safe += 1
                if cell.flagged:
                    self.flagged_count += 1
        self.version += 1

    # returns a list of all neighbouring cells
    def neighbours(self, x, y):
        for dy in (-1, 0, 1):
            for dx in (-1, 0, 1):
                if dx == 0 and dy == 0:
                    continue
                nx, ny = x + dx, y + dy
                if 0 <= nx < self.width and 0 <= ny < self.height:  # boundary check
                    yield nx, ny

    # generates board with random mine placement and assigns numbers to cells
    def generate_board(self, safe_x, safe_y, safe_area=False):
        # safe_area=False (classic): only the clicked cell is guaranteed safe.
        # safe_area=True (practice/no-guessing): clear the neighbours too, which
        # gives the traditional zero-cell opening. On very dense small boards
        # that is impossible, so fall back to protecting only the clicked cell.
        safe_cells = {(safe_x, safe_y)}
        if safe_area:
            safe_cells |= set(self.neighbours(safe_x, safe_y))
            if self.width * self.height - len(safe_cells) < self.MineCount:
                safe_cells = {(safe_x, safe_y)}

        possible_positions = [
            (x, y)
            for y in range(self.height)
            for x in range(self.width)
            if (x, y) not in safe_cells
        ]

        self.mines = set(random.sample(possible_positions, self.MineCount))

        self.revealed_safe = 0
        self.flagged_count = 0
        self.exploded = None
        self.state = BoardState.PLAYING
        for row in self.board:
            for cell in row:
                cell.mine = False
                cell.revealed = False
                cell.flagged = False

        for x, y in self.mines:
            self.board[y][x].mine = True

        for row in self.board:
            for cell in row:
                cell.analyse(self)

        self.version += 1

    # returns cell at given coords
    def cell_at(self, x, y):
        # bounds check so callers can pass mouse coords without crashing
        if 0 <= x < self.width and 0 <= y < self.height:
            return self.board[y][x]
        return None

    # reveals and flood-fills from the clicked cell using an explicit stack
    # (recursion overflowed on large custom boards)
    def reveal(self, x, y):
        cell = self.cell_at(x, y)
        if cell is None or cell.revealed or cell.flagged:
            return None
        if cell.mine:
            return cell  # caller (reveal_check) handles the boom

        # flood fill: zero cells push their neighbours, numbered cells stop it
        stack = [(x, y)]
        changed = False
        while stack:
            cx, cy = stack.pop()
            current = self.cell_at(cx, cy)
            if current is None or current.revealed or current.flagged:
                continue
            current.revealed = True
            self.revealed_safe += 1
            changed = True
            if current.number == 0:
                stack.extend(self.neighbours(cx, cy))

        if changed:
            self.version += 1
        return cell

    # runs reveal and checks if game win/lost after action
    def reveal_check(self, x, y):
        hit = self.reveal(x, y)
        if hit is not None and hit.mine:
            # remember where we died so the renderer can show the red mine
            self.exploded = (hit.x, hit.y)
            self.reveal_mines()
            self.state = BoardState.LOST
            self.version += 1
        elif self.is_won():
            self.state = BoardState.WON
            self.version += 1
        return hit

    # returns number of mines - flagged cells (may be negative if over-flagged)
    def remaining_mines(self):
        self.mines_remaining = self.MineCount - self.flagged_count
        return self.mines_remaining

    # toggles flagged state of cell
    def toggle_flag(self, x, y):
        cell = self.cell_at(x, y)
        if cell is None or cell.revealed:  # cant flag whats already open
            return False
        cell.flagged = not cell.flagged
        self.flagged_count += 1 if cell.flagged else -1
        self.version += 1
        return cell.flagged

    # prints text representation of board, for terminal testing
    def show_board(self):
        # F = flag, . = hidden, M = mine, otherwise the number
        for row in self.board:
            print(" ".join(
                "F" if cell.flagged else
                "." if not cell.revealed else
                "M" if cell.mine else str(cell.number)
                for cell in row
            ))

    # returns True if all safe cells are revealed
    def is_won(self):
        return self.revealed_safe >= self.safe_cell_count

    # reveals all mines at gameover
    def reveal_mines(self):
        for row in self.board:
            for cell in row:
                if cell.mine:
                    cell.revealed = True

    # ensures a safe first click
    # relocates mines if first click is a mine
    def check_firstclick(self, x, y, safe_area=False):
        # safe_area is passed through so each mode can pick its own opening
        if self.firstClick:
            self.generate_board(x, y, safe_area=safe_area)
            self.reveal_check(x, y)
            self.firstClick = False

    # solver tester thing
    def autostart(self):
        self.check_firstclick(0, 0, safe_area=True)

    # chord function, reveals all surrounding cells
    # if number of neighbouring flagged cells = number of mines around cell
    def chord(self, x, y):
        cell = self.cell_at(x, y)
        if cell is None or not cell.revealed or cell.number == 0:
            return  # only numbered, already-revealed tiles can chord

        flagged_count = 0
        for nx, ny in self.neighbours(x, y):
            if self.cell_at(nx, ny).flagged:
                flagged_count += 1

        if flagged_count == cell.number:  # reveals all surrounding cells if no. flagged = number of mines around cell
            for nx, ny in self.neighbours(x, y):
                neighbour_cell = self.cell_at(nx, ny)
                if not neighbour_cell.revealed and not neighbour_cell.flagged:
                    self.reveal_check(nx, ny)

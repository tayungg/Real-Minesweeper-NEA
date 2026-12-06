"""draws board and surrounding things+

drawn at 16x16 then scaled


expected files in assets/:
    clock_0.png ... clock_9.png, clock_-.png, clock_blank.png   (13x23)
    face_smile.png, face_pressed.png, face_ooh.png,
    face_cool.png, face_dead.png                                (24x24)
    blank.png (hidden tile), 0.png (revealed, empty), 1.png ... 8.png, (16x16)
    flag.png, mine.png, mine_end.png (the mine you hit), mine_cross.png (wrong flag)
"""
import pygame
from pathlib import Path

from board import BoardState

ASSET_DIR = Path(__file__).resolve().parent / "assets"

WHITE = (255, 255, 255)
GREY = (192, 192, 192)
DARK = (128, 128, 128)

CELL = 16  # native tile size, matches the 16x16 sprites in assets/
BOARD_X, BOARD_Y = 12, 55      # top-left of the first cell on the native panel

FACE_SMILE, FACE_PRESSED, FACE_OOH, FACE_COOL, FACE_DEAD = range(5)
FACE_FILES = ["face_smile", "face_pressed", "face_ooh", "face_cool", "face_dead"]


def bevel(surface, rect, thickness, raised):
    """3D border: raised = light top/left, sunken = dark top/left."""
    # classic win95-ish edge, drawn line by line for each pixel of thickness
    x, y, w, h = rect
    top_left, bottom_right = (WHITE, DARK) if raised else (DARK, WHITE)
    for i in range(thickness):
        pygame.draw.line(surface, top_left, (x + i, y + i), (x + w - 1 - i, y + i))
        pygame.draw.line(surface, top_left, (x + i, y + i), (x + i, y + h - 1 - i))
        pygame.draw.line(surface, bottom_right, (x + i, y + h - 1 - i), (x + w - 1 - i, y + h - 1 - i))
        pygame.draw.line(surface, bottom_right, (x + w - 1 - i, y + i), (x + w - 1 - i, y + h - 1 - i))


class ClassicRenderer:
    def __init__(self, asset_dir=ASSET_DIR):
        def load(name):
            return pygame.image.load(asset_dir / f"{name}.png").convert()   # display must exist

        # digits for the mine/timer counters, keyed by the char we render
        self.digits = {str(d): load(f"clock_{d}") for d in range(10)}
        self.digits["-"] = load("clock_-")
        self.digits[" "] = load("clock_blank")

        self.faces = [load(name) for name in FACE_FILES]

        self.tiles = {
            "hidden": load("blank"),
            "blank": load("0"),
            "flag": load("flag"),
            "mine": load("mine"),
            "mine_hit": load("mine_end"),
            "mine_wrong": load("mine_cross"),
        }
        self.numbers = {n: load(str(n)) for n in range(1, 9)}

        # caches: render the panel once per change, then scale once per size
        self._panel = None
        self._panel_key = None
        self._scaled = None
        self._scaled_key = None

    # ---- geometry ----
    @staticmethod
    def native_size(cols, rows):
        return cols * CELL + 24, rows * CELL + 67

    def scaled_size(self, board, scale):
        width, height = self.native_size(board.width, board.height)
        return round(width * scale), round(height * scale)

    def face_rect(self, cols):
        width, _ = self.native_size(cols, 1)
        return pygame.Rect(9 + (width - 18 - 24) // 2, 15, 24, 24)

    def centred_offset(self, board, scale, screen_width, top=190):
        """Top-left screen position that centres the panel horizontally."""
        width, _ = self.native_size(board.width, board.height)
        return (screen_width // 2 - round(width * scale) // 2, top)

    # ---- hit-testing (screen position -> board) ----
    @staticmethod
    def to_native(pos, offset, scale):
        return (pos[0] - offset[0]) / scale, (pos[1] - offset[1]) / scale

    def cell_at(self, board, pos, offset, scale):
        # convert screen pixels -> native panel -> grid cell
        nx, ny = self.to_native(pos, offset, scale)
        nx, ny = nx - BOARD_X, ny - BOARD_Y
        if nx < 0 or ny < 0:
            return None
        return board.cell_at(int(nx // CELL), int(ny // CELL))

    def face_hit(self, board, pos, offset, scale):
        nx, ny = self.to_native(pos, offset, scale)
        return self.face_rect(board.width).collidepoint(nx, ny)

    # ---- drawing ----
    def draw(self, surface, board, offset, scale, seconds, face=FACE_SMILE, pressed=()):
        """Draw the whole panel onto `surface` at `offset`, scaled by `scale`."""
        pressed_key = tuple(sorted((c.x, c.y) for c in pressed))
        panel_key = (id(board), board.version, seconds, face, pressed_key)

        # only redraw the native-size panel when something actually changed
        if panel_key != self._panel_key:
            self._panel = self.render(board, seconds, face, pressed)
            self._panel_key = panel_key
            self._scaled = None

        size = self.scaled_size(board, scale)
        scaled_key = (panel_key, size)
        # skip the expensive scale when the target size hasnt changed
        if scaled_key != self._scaled_key:
            if size == self._panel.get_size():
                self._scaled = self._panel
            else:
                self._scaled = pygame.transform.scale(self._panel, size)
            self._scaled_key = scaled_key

        surface.blit(self._scaled, offset)

    def render(self, board, seconds, face, pressed):
        # draws everything at native 16x16-ish scale, scaling happens later
        width, height = self.native_size(board.width, board.height)
        surf = pygame.Surface((width, height))
        surf.fill(GREY)

        bevel(surf, (0, 0, width, height), 3, raised=True)               # outer frame
        bevel(surf, (9, 9, width - 18, 37), 2, raised=False)             # header box
        self.draw_counter(surf, 15, 15, board.remaining_mines())         # mines left
        self.draw_counter(surf, width - 15 - 41, 15, seconds)            # timer
        surf.blit(self.faces[face], self.face_rect(board.width).topleft)
        bevel(surf, (9, 52, board.width * CELL + 6, board.height * CELL + 6), 3, raised=False)

        for row in board.board:
            for cell in row:
                sprite = self.cell_sprite(board, cell, cell in pressed)
                surf.blit(sprite, (BOARD_X + cell.x * CELL, BOARD_Y + cell.y * CELL))
        return surf

    def draw_counter(self, surf, x, y, value):
        # clamp to 3 digits, negative values render like "-01"
        value = max(-99, min(999, value))
        text = f"-{-value:02d}" if value < 0 else f"{value:03d}"
        bevel(surf, (x, y, 41, 25), 1, raised=False)
        for i, ch in enumerate(text):
            surf.blit(self.digits[ch], (x + 1 + 13 * i, y + 1))

    def cell_sprite(self, board, cell, pressed):
        # order matters: wrong flags and won-state flags look different
        lost = board.state == BoardState.LOST
        won = board.state == BoardState.WON
        if lost and cell.flagged and not cell.mine:
            return self.tiles["mine_wrong"]
        if cell.flagged or (won and cell.mine):
            return self.tiles["flag"]
        if cell.revealed:
            if cell.mine:
                hit = (cell.x, cell.y) == getattr(board, "exploded", None)
                return self.tiles["mine_hit" if hit else "mine"]
            return self.numbers[cell.number] if cell.number else self.tiles["blank"]
        if lost and cell.mine:
            return self.tiles["mine"]
        return self.tiles["blank"] if pressed else self.tiles["hidden"]

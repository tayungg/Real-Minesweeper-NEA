from enum import Enum, auto
from pathlib import Path

import pygame

from board import Board, BoardState
from screens.base_screen import Screen


class GameScreen(Screen):
    #pygame display and input for the game/board

    def __init__(
        self,
        app,
        width=10,
        height=10,
        mine_count=10,
        board_offset=None,
        cell_size=32,
    ):
        super().__init__(app) 
        self.board = Board(width, height, mine_count)
        self.board.generate_board()
        self.board_offset = board_offset
        self.cell_size = cell_size
        self.images = self._load_images()
        self.font = pygame.font.Font(None, 48)
        self.hovered_cell = []

        if self.board_offset is None:
            # default to centring the board in the window
            board_rect = pygame.Rect(0, 0, width * cell_size, height * cell_size)
            board_rect.center = app.screen.get_rect().center
            board_offset = board_rect.topleft
        self.board_offset = board_offset

    def _load_images(self):
        # screens/ is one level below the project root, so go up twice
        asset_dir = Path(__file__).resolve().parent.parent / "assets"
        # load all sprites then scale them to the current cell size
        images = {
            "blank": pygame.image.load(asset_dir / "blank.png"),
            "flag": pygame.image.load(asset_dir / "flag.png"),
            "mine_end": pygame.image.load(asset_dir / "mine_end.png"),
        }
        for number in range(9):
            images[number] = pygame.image.load(asset_dir / f"{number}.png")
        return {
            key: pygame.transform.scale(image, (self.cell_size, self.cell_size))
            for key, image in images.items()
        }


    def cell_from_position(self, position):
        # screen pixels -> grid coords, board.cell_at handles the bounds check
        x = (position[0] - self.board_offset[0]) // self.cell_size
        y = (position[1] - self.board_offset[1]) // self.cell_size
        return self.board.cell_at(x, y)


    def handle_event(self, event):
        left_click = right_click = None
        if event.type == pygame.MOUSEBUTTONUP:
            if event.button == 1:
                left_click = event.pos
            elif event.button == 3:
                right_click = event.pos


        if self.board.state == BoardState.PLAYING:
            if left_click is not None:
                cell = self.cell_from_position(left_click)
                if cell is not None:
                    if self.board.firstClick: #runs first click check to ensure no mines on first lmb
                        self.board.check_firstclick(cell.x, cell.y)
                    if cell.revealed: #if lmb on a revealed cell, chords
                        self.board.chord(cell.x, cell.y)
                    if not cell.flagged and not cell.revealed: #unrevealed + unflagged cell is revealed on lmb
                        self.board.reveal_check(cell.x, cell.y)
            if right_click is not None: #flags cell on rmb
                cell = self.cell_from_position(right_click)
                if cell is not None:
                    self.board.toggle_flag(cell.x, cell.y)
        else:  #if lost or won, click resets board
            if left_click is not None:
                self.board.reset()
                self.board.state = BoardState.PLAYING

    def update(self):
        # hover preview, same idea as the real game screen
        self.hovered_cell = []
        if pygame.mouse.get_pressed()[0]:
            cell = self.cell_from_position(pygame.mouse.get_pos())
            if cell is not None and not cell.revealed and not cell.flagged:
                self.hovered_cell = [cell]
            if cell is not None and cell.revealed:
                self.hovered_cell = [cell]
                for nx, ny in self.board.neighbours(cell.x, cell.y):
                    neighbour_cell = self.board.cell_at(nx, ny)
                    if neighbour_cell is not None and not neighbour_cell.revealed and not neighbour_cell.flagged:
                        self.hovered_cell.append(neighbour_cell)

    def draw(self, surface):
        # pick the right sprite per cell, then blit at its screen position
        for row in self.board.board:
            for cell in row:
                if cell.revealed:
                    image = self.images["mine_end"] if cell.mine else self.images[cell.number]
                elif cell.flagged:
                    image = self.images["flag"]
                elif cell in self.hovered_cell:
                    image = self.images[0]
                else:
                    image = self.images["blank"]

                position = (
                    self.board_offset[0] + cell.x * self.cell_size,
                    self.board_offset[1] + cell.y * self.cell_size,
                )
                surface.blit(image, position)

        if self.board.state in (BoardState.LOST, BoardState.WON):
            # win/lose banner like the real one
            won = (self.board.state == BoardState.WON)
            text = "won" if won else "loser"
            colour = "green" if won else "red"
            banner = self.font.render(text, True, colour)
            surface.blit(banner, banner.get_rect(center=(surface.get_width() // 2, 100)))

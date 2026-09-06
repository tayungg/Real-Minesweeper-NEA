from pathlib import Path

import pygame

from board import Board, BoardState
from csp_solver import find_move, make_move
from screens.base_screen import Screen
from config import PRESETS, GAMEMODES


class GameScreen(Screen):
    """Pygame presentation and input controller for a Minesweeper board."""

    def __init__(self, app, preset="Beginner", mode="Classic", cell_size=30):
        super().__init__(app)
        self.cell_size = cell_size
        self.preset = preset
        self.mode = mode

        self.preset_tabs = self.make_tabs(list(PRESETS), y=20)
        self.mode_tabs = self.make_tabs(list(GAMEMODES), y=60)
        self.step_button = pygame.Rect(20, 100, 140, 40)
        self.solve_button = pygame.Rect(180, 100, 140, 40)

        self.font = pygame.font.Font(None, 28)
        self.banner_font = pygame.font.Font(None, 48)
        self.hovered_cell = []
        self.images = self.load_images()
        self.last_action = None
        self.new_game()


    def make_tabs(self, labels, y):
        tabs = {}
        x = 20
        for label in labels:
            w = 8 * len(label) + 20
            tabs[label] = pygame.Rect(x, y, w, 30)
            x += w + 10
        return tabs


    def load_images(self):
        asset_dir = Path(__file__).resolve().parent.parent / "assets"
        images = {
            "blank": pygame.image.load(asset_dir / "blank.png"),
            "flag": pygame.image.load(asset_dir / "flag.png"),
            "mine_end": pygame.image.load(asset_dir / "mine_end.png"),
        }
        for number in range(9):
            images[number] = pygame.image.load(asset_dir / f"{number}.png")
        # return {
        #     key: pygame.transform.scale(image, (self.cell_size, self.cell_size))
        #     for key, image in images.items()
        # }
        for key, image in images.items():
            images[key] = pygame.transform.scale(image, (self.cell_size, self.cell_size))
        return images
    

    def new_game(self):
        width, height, mine_count = PRESETS[self.preset]
        generator = GAMEMODES[self.mode]
        self.board = generator(width, height, mine_count)

        board_rect = pygame.Rect(0, 0, width * self.cell_size, height * self.cell_size)
        board_rect.centerx = self.app.screen.get_rect().centerx
        board_rect.top = 170
        self.board_offset = board_rect.topleft
        self.hovered_cell = []


    def cell_from_position(self, position):
        x = (position[0] - self.board_offset[0]) // self.cell_size
        y = (position[1] - self.board_offset[1]) // self.cell_size
        return self.board.cell_at(x, y)


    def handle_event(self, event):
        if event.type != pygame.MOUSEBUTTONUP:
            return

        # mode/preset tabs always clickable
        for label, rect in self.preset_tabs.items():
            if rect.collidepoint(event.pos) and label != self.preset:
                self.preset = label
                self.new_game()
                return
        for label, rect in self.mode_tabs.items():
            if rect.collidepoint(event.pos) and label != self.mode:
                self.mode = label
                self.new_game()
                return

        left_click = event.pos if event.button == 1 else None
        right_click = event.pos if event.button == 3 else None

        if self.board.state == BoardState.PLAYING:
            if left_click is not None:
                if self.step_button.collidepoint(event.pos): 
                    move = find_move(self.board)
                    self.last_action = make_move(self.board, move)
                if self.solve_button.collidepoint(event.pos):
                    while self.board.state == BoardState.PLAYING:
                        move = find_move(self.board)
                        self.last_action =make_move(self.board, move)

                cell = self.cell_from_position(left_click)
                if cell is not None:
                    if self.board.firstClick:
                        self.board.check_firstclick(cell.x, cell.y)
                    if cell.revealed:
                        self.board.chord(cell.x, cell.y)
                    if not cell.flagged and not cell.revealed:
                        self.board.reveal_check(cell.x, cell.y)

            if right_click is not None:
                cell = self.cell_from_position(right_click)
                if cell is not None:
                    self.board.toggle_flag(cell.x, cell.y)
        else:
            if left_click is not None:
                self.new_game()


    def update(self):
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
        self.draw_tabs(surface, self.preset_tabs, self.preset)
        self.draw_tabs(surface, self.mode_tabs, self.mode)

        pygame.draw.rect(surface, "grey30", self.step_button) #step button
        text = self.font.render("Step", True, "white")
        surface.blit(text, text.get_rect(center=self.step_button.center))

        pygame.draw.rect(surface, "grey30", self.solve_button) #solve button
        text = self.font.render("Solve", True, "white")
        surface.blit(text, text.get_rect(center=self.solve_button.center))

        if self.last_action is not None:
            text = self.font.render(self.last_action, True, "black")
            text_rect = text.get_rect(bottomleft=(20, surface.get_height() - 20))
            surface.blit(text, text_rect)

        self.draw_board(surface)

        text = self.font.render(f"Mines remaining: {self.board.remaining_mines()}", True, "black")
        text_rect = text.get_rect(bottomleft=(self.board_offset[0], self.board_offset[1] - 10))
        surface.blit(text, text_rect)

        if self.board.state in (BoardState.LOST, BoardState.WON):
            won = self.board.state == BoardState.WON
            text = "You won! Click to play again" if won else "Game over. Click to play again"
            colour = "green" if won else "red"
            banner = self.banner_font.render(text, True, colour)
            surface.blit(banner, banner.get_rect(center=(surface.get_width() // 2, 100)))


    def draw_tabs(self, surface, tabs, selected):
        for label, rect in tabs.items():
            colour = "green" if label == selected else "grey30"
            pygame.draw.rect(surface, colour, rect, border_radius=4)
            text = self.font.render(label, True, "white")
            surface.blit(text, text.get_rect(center=rect.center))


    def draw_board(self, surface):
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
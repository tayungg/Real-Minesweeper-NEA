from pathlib import Path

import pygame

from board import Board, BoardState
from csp_solver import find_move, make_move
from screens.base_screen import Screen
from config import PRESETS, GAMEMODES
from screens.button import Button


class GameScreen(Screen):
    """Pygame presentation and input controller for a Minesweeper board."""

    def __init__(self, app, preset="Beginner", mode="Classic", cell_size=30, scale=1.0):
        super().__init__(app)
        self.cell_size = cell_size
        self.preset = preset
        self.mode = mode
        self.scale = scale

        self.font = pygame.font.Font(None, 28)
        self.banner_font = pygame.font.Font(None, 48)
        self.hovered_cell = []
        self.dragging = False
        self.drag_start = None
        self.board_start = None
        self.images = self.load_images()
        self.last_action = None
        self.solver_On = False
        self.new_game()

        self.screen_borders = {
            "top": 0,
            "bottom": self.app.screen_size[1],
            "left": 0,
            "right": self.app.screen_size[0],
        }

    #buttons
        buttonbg = "#1A1A1A"
        textcolour = "#FFFFFF"
        selectcolour = "#303030"
        self.buttons = [
            Button(pygame.Rect(self.screen_borders["right"] - 200 , 100, 140, 40), "Step", self.font, self.step_button_action, "#1A1A1A", "#FFFFFF", "#303030"),
            Button(pygame.Rect(self.screen_borders["right"] - 200, 150, 140, 40), "Solve", self.font, self.solve_button_action, "#1A1A1A", "#FFFFFF", "#303030"),
            Button(pygame.Rect(340, 100, 140, 40), "Reset", self.font, self.new_game, "#1A1A1A", "#FFFFFF", "#303030"),
            #Difficulty presets
            Button(pygame.Rect(270, 50, 140, 40), "Beginner", self.font, lambda: self.set_preset("Beginner"), "#1A1A1A", "#FFFFFF", "#303030"),
            Button(pygame.Rect(410, 50, 140, 40), "Intermediate", self.font, lambda: self.set_preset("Intermediate"), "#1A1A1A", "#FFFFFF", "#303030"),
            Button(pygame.Rect(550, 50, 140, 40), "Expert", self.font, lambda: self.set_preset("Expert"), "#1A1A1A", "#FFFFFF", "#303030"),
            Button(pygame.Rect(690, 50, 140, 40), "Custom", self.font, lambda: self.set_preset("Custom"), "#1A1A1A", "#FFFFFF", "#303030"),
            #left bar
            Button(pygame.Rect(40, 50, 140, 40), "Back to Menu", self.font, self.app.go_to_menu, "#1A1A1A", "#FFFFFF", "#303030"),
            Button(pygame.Rect(40, 100, 140, 40), "Settings", self.font, self.app.go_to_settings, "#1A1A1A", "#FFFFFF", "#303030"),
            Button(pygame.Rect(40, 150, 140, 40), "Stats", self.font, self.app.go_to_stats, "#1A1A1A", "#FFFFFF", "#303030"),
             #modes
            Button(pygame.Rect(40, 220, 140, 40), "Classic", self.font, lambda: self.set_mode("Classic"), "#1A1A1A", "#FFFFFF", "#303030"),
            Button(pygame.Rect(40, 260, 140, 40), "No Guessing", self.font, lambda: self.set_mode("No Guessing"), "#1A1A1A", "#FFFFFF", "#303030"),
            ]


    #Event handler
    def handle_event(self, event):
        self.handle_button_event(event)
        self.handle_drag_event(event)
        self.handle_board_event(event)

    
    # def make_tabs(self, labels, y):
    #     tabs = {}
    #     x = 20
    #     for label in labels:
    #         w = 8 * len(label) + 20
    #         tabs[label] = pygame.Rect(x, y, w, 30)
    #         x += w + 10
    #     return tabs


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
        self.board = Board(width, height, mine_count)

        board_rect = pygame.Rect(0, 0, width * self.cell_size, height * self.cell_size)
        board_rect.centerx = self.app.screen.get_rect().centerx
        board_rect.top = 250
        self.board_offset = board_rect.topleft
        self.hovered_cell = []

    def handle_first_click(self, x, y):
        if self.board.firstClick:
            self.new_game()
            generator = GAMEMODES[self.mode]
            width, height, mine_count = PRESETS[self.preset]
            self.board = generator(width, height, mine_count, x, y)
            self.board.firstClick = False

    def cell_from_position(self, position):
        x = (position[0] - self.board_offset[0]) // self.cell_size
        y = (position[1] - self.board_offset[1]) // self.cell_size
        return self.board.cell_at(x, y)

    def update(self):
        if self.solver_On and self.board.state == BoardState.PLAYING:
            move = find_move(self.board)
            if move is not None:
                self.last_action = make_move(self.board, move)

        if self.board.state != BoardState.PLAYING:
            self.solver_On = False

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
        # self.draw_tabs(surface, self.preset_tabs, self.preset)
        # self.draw_tabs(surface, self.mode_tabs, self.mode)
        
        for button in self.buttons:
            button.draw(surface, selected=False)

        if self.last_action is not None:
            text = self.font.render(self.last_action, True, "black")
            text_rect = text.get_rect(bottomleft=(20, surface.get_height() - 20))
            surface.blit(text, text_rect)

        self.draw_board(surface)

        text = self.font.render(f"Mines remaining: {self.board.remaining_mines()}", True, "red")
        text_rect = text.get_rect(bottomleft=(self.board_offset[0], self.board_offset[1] - 10))
        surface.blit(text, text_rect)

        if self.board.state in (BoardState.LOST, BoardState.WON):
            won = self.board.state == BoardState.WON
            text = "You won! Click to play again" if won else "Game over. Click to play again"
            colour = "green" if won else "red"
            banner = self.banner_font.render(text, True, colour)
            surface.blit(banner, banner.get_rect(center=(surface.get_width() // 2, 100)))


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


    def move_board(self, dx, dy):
        x = self.board_offset[0] + dx
        y = self.board_offset[1] + dy

        board_width = self.board.width * self.cell_size
        board_height = self.board.height * self.cell_size

        x = max(-board_width + 100,
                min(x, self.app.screen_size[0] - 100))

        y = max(-board_height + 100,
                min(y, self.app.screen_size[1] - 100))

        self.board_offset = (x, y)

    #event handling
    def handle_board_event(self, event):
        if event.type != pygame.MOUSEBUTTONUP:
            return

        left_click = event.pos if event.button == 1 else None
        right_click = event.pos if event.button == 3 else None

        if self.board.state == BoardState.PLAYING:
            if left_click is not None:
                cell = self.cell_from_position(left_click)
                if cell is not None:
                    self.handle_first_click(cell.x, cell.y)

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

    def handle_button_event(self, event):
        for button in self.buttons:
            if button.handle_event(event):
                return


    def handle_drag_event(self, event):
        if event.type == pygame.MOUSEMOTION:
            if self.dragging:
                self.move_board(event.rel[0], event.rel[1])

        if event.type == pygame.MOUSEBUTTONUP:
            if event.button == 2:
                self.dragging = False
                return

        if event.type == pygame.MOUSEBUTTONDOWN:
            if event.button == 2:
                self.dragging = True
                self.drag_start = event.pos
                self.board_start = self.board_offset
                return

    #buttons
    def step_button_action(self):
        move = find_move(self.board)
        if move is not None:
            self.last_action = make_move(self.board, move)
        else:
            self.last_action = "No safe moves available"

    def solve_button_action(self):
        self.solver_On = not self.solver_On

    def set_preset(self, preset):
        self.preset = preset
        self.new_game()

    def set_mode(self, mode):
        self.mode = mode
        self.new_game()

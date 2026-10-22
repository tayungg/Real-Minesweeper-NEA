import pygame

from board import Board, BoardState
from board_renderer import ClassicRenderer, CELL, FACE_SMILE, FACE_OOH, FACE_COOL, FACE_DEAD
from config import PRESETS, GAMEMODES
from csp_solver import find_move, make_move
from screens.base_screen import Screen
from screens.button import Button


class GameScreen(Screen):
    """Pygame presentation and input controller for a Minesweeper board."""

    def __init__(self, app, preset="Beginner", mode="Classic", cell_size=None, scale=1.0):
        super().__init__(app)
        self.settings = app.settings
        self.cell_size = cell_size or self.settings["cell_size"]
        self.preset = preset
        self.mode = mode
        self.scale = scale

        self.font = pygame.font.Font(None, 28)
        self.banner_font = pygame.font.Font(None, 48)
        self.hovered_cell = []
        self.dragging = False
        self.drag_start = None
        self.board_start = None


        self.renderer = ClassicRenderer()
        self.start_ms = None
        self.final_seconds = 0
        self.last_action = None
        self.solver_On = False
        self.new_game()
        self.applied_settings = self.settings_snapshot()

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
            Button(pygame.Rect(40, 90, 140, 40), "Settings", self.font, self.app.go_to_settings, "#1A1A1A", "#FFFFFF", "#303030"),
            Button(pygame.Rect(40, 130, 140, 40), "Stats", self.font, self.app.go_to_stats, "#1A1A1A", "#FFFFFF", "#303030"),
             #modes
            Button(pygame.Rect(40, 220, 140, 40), "Classic", self.font, lambda: self.set_mode("Classic"), "#1A1A1A", "#FFFFFF", "#303030"),
            Button(pygame.Rect(40, 260, 140, 40), "No Guessing", self.font, lambda: self.set_mode("No Guessing"), "#1A1A1A", "#FFFFFF", "#303030"),
            ]

    @property
    def ui_scale(self):
        return self.cell_size / CELL 


    #Event handler
    def handle_event(self, event):
        self.handle_button_event(event)
        self.handle_drag_event(event)
        self.handle_board_event(event)



    def get_preset(self, name):
        #the Custom preset comes from the settings page
        if name == "Custom":
            return self.settings.custom_board()
        return PRESETS[name]


    def settings_snapshot(self):
        return (self.settings["cell_size"], self.settings.custom_board())


    def on_enter(self):
        #pick up any changes made on the settings page
        snapshot = self.settings_snapshot()
        if snapshot == self.applied_settings:
            return
        old_cell_size, old_custom = self.applied_settings
        self.applied_settings = snapshot

        if snapshot[0] != old_cell_size:
            self.cell_size = snapshot[0]
            self.centre_board()
        if snapshot[1] != old_custom and self.preset == "Custom":
            self.new_game()


    def centre_board(self):
        self.board_offset = self.renderer.centred_offset(
            self.board, self.ui_scale, self.app.screen.get_width())


    def new_game(self):
        width, height, mine_count = self.get_preset(self.preset)
        self.board = Board(width, height, mine_count)
        self.centre_board()
        self.hovered_cell = []
        self.start_ms = None
        self.final_seconds = 0


    def handle_first_click(self, x, y):
        if self.board.firstClick:
            self.new_game()
            generator = GAMEMODES[self.mode]
            width, height, mine_count = self.get_preset(self.preset)
            self.board = generator(width, height, mine_count, x, y)
            self.board.firstClick = False
            self.start_ms = pygame.time.get_ticks()


    def cell_from_position(self, pos):
        return self.renderer.cell_at(self.board, pos, self.board_offset, self.ui_scale)


    def face_clicked(self, pos):
        return self.renderer.face_hit(self.board, pos, self.board_offset, self.ui_scale)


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
        for button in self.buttons:
            button.draw(surface, selected=button.label in (self.preset, self.mode))

        if self.last_action is not None:
            text = self.font.render(self.last_action, True, "black")
            text_rect = text.get_rect(bottomleft=(20, surface.get_height() - 20))
            surface.blit(text, text_rect)

        self.renderer.draw(surface, self.board, self.board_offset, self.ui_scale,
                        self.elapsed_seconds(), self.face_state(), self.hovered_cell)

        if self.board.state in (BoardState.LOST, BoardState.WON):
            won = self.board.state == BoardState.WON
            text = "You won!" if won else "Game over."
            colour = "green" if won else "red"
            banner = self.banner_font.render(text, True, colour)
            surface.blit(banner, banner.get_rect(center=(surface.get_width() // 2, 100)))



    def move_board(self, dx, dy):
        x = self.board_offset[0] + dx
        y = self.board_offset[1] + dy

        panel_w, panel_h = self.renderer.native_size(self.board.width, self.board.height)
        board_width, board_height = panel_w * self.ui_scale, panel_h * self.ui_scale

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


    def handle_button_event(self, event):
        for button in self.buttons:
            if button.handle_event(event):
                return
        if event.type == pygame.MOUSEBUTTONUP and event.button == 1 and self.face_clicked(event.pos):
            self.new_game()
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

    def face_state(self):
        if self.board.state == BoardState.WON:  return FACE_COOL
        if self.board.state == BoardState.LOST: return FACE_DEAD
        if pygame.mouse.get_pressed()[0] and self.hovered_cell: return FACE_OOH
        return FACE_SMILE

    def elapsed_seconds(self):
        if self.start_ms is None:
            return 0
        if self.board.state == BoardState.PLAYING:
            self.final_seconds = (pygame.time.get_ticks() - self.start_ms) // 1000
        return min(999, self.final_seconds)
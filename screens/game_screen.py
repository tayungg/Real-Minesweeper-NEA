import pygame

from board import Board, BoardState
from board_renderer import ClassicRenderer, CELL, FACE_SMILE, FACE_OOH, FACE_COOL, FACE_DEAD
from config import PRESETS, GAMEMODES
from csp_solver import find_move, make_move
from screens.base_screen import Screen
from screens.button import Button


class GameScreen(Screen):
    """Pygame presentation and input controller for a Minesweeper board."""

    MIN_CELL_SIZE = 16
    MAX_CELL_SIZE = 64
    BOARD_TOP = 150

    def __init__(self, app, preset="Beginner", mode="Classic", cell_size=None, scale=1.0):
        super().__init__(app)
        self.settings = app.settings
        self.cell_size = cell_size or self.settings["cell_size"]
        self.zoom = self.cell_size / CELL
        self._scale = 1.0
        self.preset = preset
        self.mode = mode
        self.scale = scale

        self.font = pygame.font.Font(None, 28)
        self.small_font = pygame.font.Font(None, 22)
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
        self.solver_next_ms = 0

        self.buttons = self.make_buttons()
        self.new_game()
        self.layout()
        self.applied_settings = self.settings_snapshot()

    # ------------------------------------------------------------------ buttons
    def make_buttons(self):
        bg, fg, hover = "#1A1A1A", "#FFFFFF", "#303030"
        specs = [
            ("menu", "Menu", self.app.go_to_menu),
            ("settings", "Settings", self.app.go_to_settings),
            ("stats", "Stats", self.app.go_to_stats),
            ("classic", "Classic", lambda: self.set_mode("Classic")),
            ("no_guessing", "No Guessing", lambda: self.set_mode("No Guessing")),
            ("beginner", "Beginner", lambda: self.set_preset("Beginner")),
            ("intermediate", "Intermediate", lambda: self.set_preset("Intermediate")),
            ("expert", "Expert", lambda: self.set_preset("Expert")),
            ("custom", "Custom", lambda: self.set_preset("Custom")),
            ("reset", "Reset", self.new_game),
            ("step", "Step", self.step_button_action),
            ("solve", "Solve", self.solve_button_action),
        ]
        return {
            key: Button(pygame.Rect(0, 0, 0, 0), label, self.font, action, bg, fg, hover)
            for key, label, action in specs
        }

    def layout(self):
        """Recalculate every widget position for the current window size."""
        width, height = self.app.screen.get_size()
        pad = max(8, min(16, width // 80))
        gap = 8
        side_w = max(90, min(150, width // 8))
        side_h = 36 if height >= 560 else 32

        # left sidebar
        y = pad
        for key in ("menu", "settings", "stats"):
            self.buttons[key].place(pad, y, side_w, side_h)
            y += side_h + gap

        y += 24
        for key in ("classic", "no_guessing"):
            self.buttons[key].place(pad, y, side_w, side_h)
            y += side_h + gap

        # difficulty presets, centred at the top; shrink them on narrow windows
        preset_keys = ("beginner", "intermediate", "expert", "custom")
        available = width - 2 * pad - 2 * side_w - 3 * gap
        preset_w = max(60, min(112, available // len(preset_keys)))
        total = len(preset_keys) * preset_w + (len(preset_keys) - 1) * gap
        x = max(pad + side_w + gap, (width - total) // 2)
        for key in preset_keys:
            self.buttons[key].place(x, pad, preset_w, side_h)
            x += preset_w + gap

        # solve controls, top right
        action_x = width - pad - side_w
        y = pad
        for key in ("solve", "step", "reset"):
            self.buttons[key].place(action_x, y, side_w, side_h)
            y += side_h + gap

        self.sidebar_bottom = y
        self.centre_board()

    def update_scale(self):
        """Scale the board so it fits the window, then apply the user's zoom."""
        width, height = self.app.screen.get_size()
        native_w, native_h = self.renderer.native_size(self.board.width, self.board.height)
        available_w = max(120, width - 32)
        available_h = max(120, height - self.BOARD_TOP - 32)
        fit = min(available_w / native_w, available_h / native_h)
        self._scale = max(0.1, min(fit * self.zoom, 4.0))

    @property
    def ui_scale(self):
        return self._scale

    # --------------------------------------------------------------- game state
    def get_preset(self, name):
        # the Custom preset comes from the settings page
        if name == "Custom":
            return self.settings.custom_board()
        return PRESETS[name]

    def settings_snapshot(self):
        return (self.settings["cell_size"], self.settings.custom_board())

    def on_enter(self):
        # pick up any changes made on the settings page
        snapshot = self.settings_snapshot()
        if snapshot != self.applied_settings:
            old_cell_size, old_custom = self.applied_settings
            self.applied_settings = snapshot

            if snapshot[0] != old_cell_size:
                self.cell_size = snapshot[0]
                self.zoom = self.cell_size / CELL
            if snapshot[1] != old_custom and self.preset == "Custom":
                self.new_game()
        self.layout()

    def on_resize(self):
        self.layout()

    def centre_board(self):
        self.update_scale()
        self.board_offset = self.renderer.centred_offset(
            self.board, self.ui_scale, self.app.screen.get_width(), top=self.BOARD_TOP)

    def new_game(self):
        width, height, mine_count = self.get_preset(self.preset)
        self.board = Board(width, height, mine_count)
        self.hovered_cell = []
        self.start_ms = None
        self.final_seconds = 0
        self.last_action = None
        self.solver_On = False
        self.dragging = False
        self.centre_board()

    def start_game(self, x, y):
        """Generate the board on the first click so it is always safe."""
        width, height, mine_count = self.get_preset(self.preset)
        generator = GAMEMODES[self.mode]
        try:
            self.board = generator(width, height, mine_count, x, y)
        except ValueError as error:
            self.last_action = str(error)
            self.new_game()
            return
        self.board.firstClick = False
        self.start_ms = pygame.time.get_ticks()
        self.final_seconds = 0
        self.last_action = None
        self.centre_board()

    def handle_first_click(self, x, y):
        self.start_game(x, y)

    def cell_from_position(self, pos):
        return self.renderer.cell_at(self.board, pos, self.board_offset, self.ui_scale)

    def face_clicked(self, pos):
        return self.renderer.face_hit(self.board, pos, self.board_offset, self.ui_scale)

    def update(self):
        if self.solver_On and self.board.state == BoardState.PLAYING:
            now = pygame.time.get_ticks()
            if now >= self.solver_next_ms:
                move = find_move(self.board)
                if move is not None:
                    self.last_action = make_move(self.board, move)
                self.solver_next_ms = now + 60  # visible, once-per-~16-frames solving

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

    # ------------------------------------------------------------------- drawing
    def draw(self, surface):
        selected = {self.preset, self.mode}
        for button in self.buttons.values():
            button.draw(surface, selected=button.label in selected)

        if self.last_action is not None:
            text = self.small_font.render(self.last_action, True, "#CCCCCC")
            text_rect = text.get_rect(bottomleft=(20, surface.get_height() - 20))
            surface.blit(text, text_rect)

        hint = self.small_font.render(
            "Scroll to zoom  |  Middle-drag to pan  |  R to reset  |  F10 minimize  |  Esc for menu",
            True, "#666666")
        surface.blit(hint, hint.get_rect(bottomright=(surface.get_width() - 20,
                                                      surface.get_height() - 20)))

        self.renderer.draw(surface, self.board, self.board_offset, self.ui_scale,
                           self.elapsed_seconds(), self.face_state(), self.hovered_cell)

        if self.board.state in (BoardState.LOST, BoardState.WON):
            won = self.board.state == BoardState.WON
            text = "You won!" if won else "Game over."
            colour = "green" if won else "red"
            banner = self.banner_font.render(text, True, colour)
            surface.blit(banner, banner.get_rect(center=(surface.get_width() // 2, 90)))

    def move_board(self, dx, dy):
        x = self.board_offset[0] + dx
        y = self.board_offset[1] + dy

        panel_w, panel_h = self.renderer.scaled_size(self.board, self.ui_scale)
        width, height = self.app.screen.get_size()

        x = max(-panel_w + 100, min(x, width - 100))
        y = max(-panel_h + 100, min(y, height - 100))
        self.board_offset = (x, y)

    # ------------------------------------------------------------- event handling
    def handle_event(self, event):
        if self.handle_zoom_event(event):
            return
        if self.handle_button_event(event):
            return
        if self.handle_key_event(event):
            return
        self.handle_drag_event(event)
        self.handle_board_event(event)

    def handle_key_event(self, event):
        if event.type != pygame.KEYDOWN:
            return False
        if event.key == pygame.K_r:
            self.new_game()
            return True
        return False

    def handle_zoom_event(self, event):
        if event.type != pygame.MOUSEWHEEL:
            return False
        step = 4 if pygame.key.get_mods() & pygame.KMOD_SHIFT else 2
        new_size = max(self.MIN_CELL_SIZE,
                       min(self.MAX_CELL_SIZE, self.cell_size + event.y * step))
        if new_size == self.cell_size:
            return False
        self.cell_size = new_size
        self.zoom = new_size / CELL
        self.settings.set("cell_size", new_size)
        self.settings.save()
        self.applied_settings = self.settings_snapshot()
        self.layout()
        return True

    def handle_board_event(self, event):
        if event.type != pygame.MOUSEBUTTONUP:
            return

        left_click = event.pos if event.button == 1 else None
        right_click = event.pos if event.button == 3 else None

        if self.board.state != BoardState.PLAYING:
            return

        if left_click is not None:
            cell = self.cell_from_position(left_click)
            if cell is not None:
                if self.board.firstClick:
                    self.start_game(cell.x, cell.y)
                    return
                if cell.revealed:
                    self.board.chord(cell.x, cell.y)
                elif not cell.flagged:
                    self.board.reveal_check(cell.x, cell.y)

        if right_click is not None:
            cell = self.cell_from_position(right_click)
            if cell is not None:
                self.board.toggle_flag(cell.x, cell.y)

    def handle_button_event(self, event):
        for button in self.buttons.values():
            if button.handle_event(event):
                return True
        if event.type == pygame.MOUSEBUTTONUP and event.button == 1 and self.face_clicked(event.pos):
            self.new_game()
            return True
        return False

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

    # -------------------------------------------------------------------- actions
    def step_button_action(self):
        if self.board.firstClick:
            self.last_action = "Reveal a tile first"
            return
        move = find_move(self.board)
        if move is not None:
            self.last_action = make_move(self.board, move)
        else:
            self.last_action = "No safe moves available"

    def solve_button_action(self):
        if self.board.firstClick:
            self.last_action = "Reveal a tile first"
            return
        self.solver_On = not self.solver_On
        self.solver_next_ms = 0

    def set_preset(self, preset):
        self.preset = preset
        self.new_game()

    def set_mode(self, mode):
        self.mode = mode
        self.new_game()

    def face_state(self):
        if self.board.state == BoardState.WON:
            return FACE_COOL
        if self.board.state == BoardState.LOST:
            return FACE_DEAD
        if pygame.mouse.get_pressed()[0] and self.hovered_cell:
            return FACE_OOH
        return FACE_SMILE

    def elapsed_seconds(self):
        if self.start_ms is None:
            return 0
        if self.board.state == BoardState.PLAYING:
            self.final_seconds = (pygame.time.get_ticks() - self.start_ms) // 1000
        return min(999, self.final_seconds)

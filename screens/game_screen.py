import pygame

# game screen = the actual minesweeper board plus all its side controls
from board import Board, BoardState
from board_renderer import ClassicRenderer, CELL, FACE_SMILE, FACE_OOH, FACE_COOL, FACE_DEAD
from config import PRESETS, GAMEMODES, Difficulty, GameMode, TRACKED_GAME_MODES
from csp_solver import find_move, make_move
from results import build_result
from screens.base_screen import Screen
from screens.CommonObjects import Button


class GameScreen(Screen):
    #pygame visual representation and input contrller for minesweeper board

    MIN_CELL_SIZE = 16
    MAX_CELL_SIZE = 64
    BOARD_TOP = 150

    def __init__(self, app, preset="Beginner", mode="Practice", cell_size=None, scale=1.0):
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
        self.hovered_cell = []  # cells drawn in the pressed/hover style
        self.dragging = False
        self.drag_start = None
        self.board_start = None

        # track both buttons so left+right can chord without also flagging
        self.left_down = False
        self.right_down = False
        self.chord_fired = False

        self.renderer = ClassicRenderer()
        self.start_ms = None  # timer starts on first click
        self.final_seconds = 0.0
        self.last_action = None  # little status line at the bottom
        self.solver_On = False
        self.solver_next_ms = 0
        self.result = None
        self.result_recorded = False
        self.finished_ms = None

        # practice mode history, capped so it cant grow forever
        self.MAX_HISTORY = 200
        self.undo_stack = []
        self.redo_stack = []

        self.buttons = self.make_buttons()
        self.new_game()
        self.layout()
        self.applied_settings = self.settings_snapshot()

    # ---------------------------------------------- buttons --------
    def make_buttons(self):
        # every button is built from (key, label, action) so layout can find it
        bg, fg, hover = "#1A1A1A", "#FFFFFF", "#303030"
        specs = [
            ("menu", "Menu", self.app.go_to_menu),
            ("settings", "Settings", self.app.go_to_settings),
            ("stats", "Stats", self.app.go_to_stats),
            ("classic", "Classic", lambda: self.set_mode("Classic")),
            ("no_guessing", "No Guessing", lambda: self.set_mode("No Guessing")),
            ("practice", "Practice", lambda: self.set_mode("Practice")),
            ("puzzle", "Puzzle", lambda: self.set_mode("Puzzle")),
            ("beginner", "Beginner", lambda: self.set_preset("Beginner")),
            ("intermediate", "Intermediate", lambda: self.set_preset("Intermediate")),
            ("expert", "Expert", lambda: self.set_preset("Expert")),
            ("custom", "Custom", lambda: self.set_preset("Custom")),
            ("reset", "Reset", self.new_game),
            ("step", "Step", self.step_button_action),
            ("solve", "Solve", self.solve_button_action),
            ("undo", "Undo", self.undo_action),
            ("redo", "Redo", self.redo_action),
        ]
        return {
            key: Button(pygame.Rect(0, 0, 0, 0), label, self.font, action, bg, fg, hover)
            for key, label, action in specs
        }

    def layout(self):
        #recalculates all object positions depending on window sizes
        width, height = self.app.screen.get_size()
        pad = max(8, min(16, width // 80))
        gap = 8
        side_w = max(90, min(150, width // 8))  # sidebar shrinks on small windows
        side_h = 36 if height >= 560 else 32

        # left sidebar
        y = pad
        for key in ("menu", "settings", "stats"):
            self.buttons[key].place(pad, y, side_w, side_h)
            y += side_h + gap

        y += 24
        for key in ("classic", "no_guessing", "practice", "puzzle"):
            self.buttons[key].place(pad, y, side_w, side_h)
            y += side_h + gap

        y += 12
        for key in ("undo", "redo"):
            self.buttons[key].place(pad, y, side_w, side_h)
            y += side_h + gap

        # difficulty presets, centred at the top
        #shrink if narrow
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
        # fit = how much the native panel can grow without clipping
        width, height = self.app.screen.get_size()
        native_w, native_h = self.renderer.native_size(self.board.width, self.board.height)
        available_w = max(120, width - 32)
        available_h = max(120, height - self.BOARD_TOP - 32)
        fit = min(available_w / native_w, available_h / native_h)
        # zoom is the user's cell size; never scale past what fits the window
        self._scale = max(0.1, min(self.zoom, fit, 4.0))

    @property
    def ui_scale(self):
        # single place the renderer/hit-testing get the current scale from
        return self._scale

    # --------------------------------------------------------------- game state
    def get_preset(self, name):
        # the Custom preset comes from the settings page
        if name == "Custom":
            return self.settings.custom_board()
        return PRESETS[name]

    def settings_snapshot(self):
        # only the settings that affect the board, compared in on_enter()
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
        # window changed size, everything needs re-placing
        self.layout()

    def centre_board(self):
        # resize-aware centring, called after any change to board/zoom/window
        self.update_scale()
        self.board_offset = self.renderer.centred_offset(
            self.board, self.ui_scale, self.app.screen.get_width(), top=self.BOARD_TOP)

    def new_game(self):
        # fresh board from the selected preset, wipes timer/history/results
        width, height, mine_count = self.get_preset(self.preset)
        self.board = Board(width, height, mine_count)
        self.hovered_cell = []
        self.start_ms = None
        self.final_seconds = 0.0
        self.finished_ms = None
        self.result = None
        self.result_recorded = False
        self.last_action = None
        self.solver_On = False
        self.dragging = False
        self.undo_stack.clear()
        self.redo_stack.clear()
        self.centre_board()

    def start_game(self, x, y):
        #generates the board only on the first click so it is always safe
        width, height, mine_count = self.get_preset(self.preset)
        generator = GAMEMODES[self.mode]
        try:
            self.board = generator(width, height, mine_count, x, y)
        except ValueError as error:
            # generation failed (e.g. no-guessing ran out of attempts).
            # reset first, then keep the message so new_game() doesnt wipe it
            self.new_game()
            self.last_action = str(error)
            return
        self.board.firstClick = False
        self.start_ms = pygame.time.get_ticks()
        self.final_seconds = 0.0
        self.finished_ms = None
        self.result = None
        self.result_recorded = False
        self.last_action = None
        self.centre_board()

    #
    def handle_first_click(self, x, y):
        # kept for older callers, start_game does the actual work now
        self.start_game(x, y)

    #
    def cell_from_position(self, pos):
        # screen pixel -> cell, delegating the maths to the renderer
        return self.renderer.cell_at(self.board, pos, self.board_offset, self.ui_scale)

    def face_clicked(self, pos):
        # clicking the smiley resets, so screens need to know its hitbox
        return self.renderer.face_hit(self.board, pos, self.board_offset, self.ui_scale)

    #
    def update(self):
        # auto-solve runs at most once every ~60ms so it looks like playing
        if self.solver_On and self.board.state == BoardState.PLAYING:
            now = pygame.time.get_ticks()
            if now >= self.solver_next_ms:
                history = self.prepare_history()
                move = find_move(self.board)
                if move is not None:
                    self.last_action = make_move(self.board, move)
                self.commit_history(history)
                self.solver_next_ms = now + 60  # visible, once-per-~16-frames solving

        # once the game is over, stop the solver and record the result once
        if self.board.state != BoardState.PLAYING:
            self.solver_On = False
            self.finish_game()

        # hover/press preview: show the cell under the mouse, or the chord set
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
        # highlight whichever preset/mode buttons are currently selected
        selected = {self.preset, self.mode}
        for button in self.buttons.values():
            button.draw(surface, selected=button.label in selected)

        if self.last_action is not None:
            text = self.small_font.render(self.last_action, True, "#CCCCCC")
            text_rect = text.get_rect(bottomleft=(20, surface.get_height() - 20))
            surface.blit(text, text_rect)

        #hint = self.small_font.render(
            #"Scroll to zoom  |  Middle-drag to pan  |  R to reset  |  Ctrl+Z undo  |  Ctrl+Y redo  |  F10 minimize  |  Esc for menu",
            #True, "#666666")
        #surface.blit(hint, hint.get_rect(bottomright=(surface.get_width() - 20,
                                                      #surface.get_height() - 20)))

        self.renderer.draw(surface, self.board, self.board_offset, self.ui_scale,
                           self.elapsed_seconds(), self.face_state(), self.hovered_cell)

        if self.board.state in (BoardState.LOST, BoardState.WON):
            # win/lose banner over the top of the board
            won = self.board.state == BoardState.WON
            text = "You won!" if won else "Game over."
            colour = "green" if won else "red"
            banner = self.banner_font.render(text, True, colour)
            surface.blit(banner, banner.get_rect(center=(surface.get_width() // 2, 90)))

    def move_board(self, dx, dy):
        # middle-drag panning, clamped so the board cant be dragged fully away
        x = self.board_offset[0] + dx
        y = self.board_offset[1] + dy

        panel_w, panel_h = self.renderer.scaled_size(self.board, self.ui_scale)
        width, height = self.app.screen.get_size()

        x = max(-panel_w + 100, min(x, width - 100))
        y = max(-panel_h + 100, min(y, height - 100))
        self.board_offset = (x, y)

    # ------------------------------------------------------------- event handling
    def handle_event(self, event):
        # try each handler in order, first one that consumes the event wins
        if self.handle_zoom_event(event):
            return
        if self.handle_button_event(event):
            return
        if self.handle_key_event(event):
            return
        self.handle_drag_event(event)
        self.handle_board_event(event)

    def handle_key_event(self, event):
        # ctrl+z undo, ctrl+shift+z / ctrl+y redo, r reset
        if event.type != pygame.KEYDOWN:
            return False
        if event.mod & pygame.KMOD_CTRL:
            if event.key == pygame.K_z:
                self.redo_action() if event.mod & pygame.KMOD_SHIFT else self.undo_action()
                return True
            if event.key == pygame.K_y:
                self.redo_action()
                return True
        if event.key == pygame.K_r:
            self.new_game()
            return True
        return False

    def handle_zoom_event(self, event):
        # mouse wheel changes cell size, shift makes it 2x faster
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
        if event.type == pygame.MOUSEBUTTONDOWN:
            self.handle_board_button_down(event)
        elif event.type == pygame.MOUSEBUTTONUP:
            self.handle_board_button_up(event)

    def handle_board_button_down(self, event):
        # remember which buttons are held, and chord if both go down together
        if event.button == 1:
            self.left_down = True
        elif event.button == 3:
            self.right_down = True
        else:
            return

        if not (self.left_down and self.right_down):
            return
        if self.board.state != BoardState.PLAYING or self.board.firstClick:
            return

        cell = self.cell_from_position(event.pos)
        if cell is not None and cell.revealed and cell.number > 0:
            history = self.prepare_history()
            self.board.chord(cell.x, cell.y)
            self.commit_history(history)
            self.chord_fired = True

    def handle_board_button_up(self, event):
        if event.button == 1:
            self.left_down = False
        elif event.button == 3:
            self.right_down = False
        else:
            return

        # if a chord just happened, swallow the release of both buttons
        if self.chord_fired:
            if not self.left_down and not self.right_down:
                self.chord_fired = False
            return

        left_click = event.pos if event.button == 1 else None
        right_click = event.pos if event.button == 3 else None

        if self.board.state != BoardState.PLAYING:
            return  # dead board, clicks do nothing

        if left_click is not None:
            cell = self.cell_from_position(left_click)
            if cell is not None:
                if self.board.firstClick:
                    self.start_game(cell.x, cell.y)  # first click generates the board
                    return
                history = self.prepare_history()
                if cell.revealed:
                    self.board.chord(cell.x, cell.y)  # click a number to chord
                elif not cell.flagged:
                    self.board.reveal_check(cell.x, cell.y)
                self.commit_history(history)

        if right_click is not None:
            # right click toggles a flag
            cell = self.cell_from_position(right_click)
            if cell is not None:
                history = self.prepare_history()
                self.board.toggle_flag(cell.x, cell.y)
                self.commit_history(history)

    def handle_button_event(self, event):
        # buttons first, then the smiley (clicking it starts a new game)
        for button in self.buttons.values():
            if button.handle_event(event):
                return True
        if event.type == pygame.MOUSEBUTTONUP and event.button == 1 and self.face_clicked(event.pos):
            self.new_game()
            return True
        return False

    def handle_drag_event(self, event):
        # middle mouse (button 2) drags the board around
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
    def history_enabled(self):
        # undo/redo only makes sense in practice mode, after the board started
        return (
            self.mode == GameMode.PRACTICE
            and self.start_ms is not None
            and not self.board.firstClick
        )

    def elapsed_ms(self):
        # freeze at finished_ms once the game is over
        if self.start_ms is None:
            return 0
        end = self.finished_ms if self.finished_ms is not None else pygame.time.get_ticks()
        return max(0, end - self.start_ms)

    def prepare_history(self):
        """Snapshot the board before a move, for practice-mode undo."""
        if not self.history_enabled():
            return None
        return (self.board.snapshot(), self.elapsed_ms(), self.board.version)

    def commit_history(self, entry):
        """Push the snapshot if the move actually changed something."""
        if entry is None:
            return
        snapshot, elapsed, version = entry
        if self.board.version == version:
            return
        self.undo_stack.append((snapshot, elapsed))
        if len(self.undo_stack) > self.MAX_HISTORY:
            self.undo_stack.pop(0)
        self.redo_stack.clear()

    def restore_history(self, snapshot, elapsed):
        # put the board back and shift the timer back to the saved moment
        self.board.restore(snapshot)
        if self.start_ms is not None:
            self.start_ms = pygame.time.get_ticks() - elapsed
        self.final_seconds = elapsed / 1000
        self.finished_ms = None
        self.result = None
        self.result_recorded = False
        self.app.last_result = None
        self.solver_On = False  # undo shouldnt keep auto-solving

    def undo_action(self):
        if self.mode != GameMode.PRACTICE:
            self.last_action = "Undo is only available in Practice mode"
            return
        if self.board.firstClick or not self.undo_stack:
            self.last_action = "Nothing to undo"
            return

        # current state goes on the redo stack before we step back
        current = (self.board.snapshot(), self.elapsed_ms())
        snapshot, elapsed = self.undo_stack.pop()
        self.redo_stack.append(current)
        self.restore_history(snapshot, elapsed)
        self.last_action = "Undo"

    def redo_action(self):
        if self.mode != GameMode.PRACTICE:
            self.last_action = "Redo is only available in Practice mode"
            return
        if not self.redo_stack:
            self.last_action = "Nothing to redo"
            return

        current = (self.board.snapshot(), self.elapsed_ms())
        snapshot, elapsed = self.redo_stack.pop()
        self.undo_stack.append(current)
        self.restore_history(snapshot, elapsed)
        self.last_action = "Redo"

    def step_button_action(self):
        # one solver move at a time, useful for watching the solver think
        if self.board.firstClick:
            self.last_action = "Reveal a tile first"
            return
        history = self.prepare_history()
        move = find_move(self.board)
        if move is not None:
            self.last_action = make_move(self.board, move)
        else:
            self.last_action = "No safe moves available"
        self.commit_history(history)

    def solve_button_action(self):
        # toggles the continuous auto-solver in update()
        if self.board.firstClick:
            self.last_action = "Reveal a tile first"
            return
        self.solver_On = not self.solver_On
        self.solver_next_ms = 0

    def set_preset(self, preset):
        # switching difficulty always starts a fresh game
        self.preset = preset
        self.new_game()

    def set_mode(self, mode):
        # switching mode also resets, since rules change
        self.mode = mode
        self.new_game()

    def face_state(self):
        # pick the smiley sprite for the current situation
        if self.board.state == BoardState.WON:
            return FACE_COOL
        if self.board.state == BoardState.LOST:
            return FACE_DEAD
        if pygame.mouse.get_pressed()[0] and self.hovered_cell:
            return FACE_OOH
        return FACE_SMILE

    def finish_game(self):
        """Build the GameResult once, the moment a game ends."""
        # guard against being called every frame after the game ends
        if self.start_ms is None or self.result_recorded:
            return
        if self.board.state == BoardState.PLAYING:
            return

        self.result_recorded = True
        self.finished_ms = pygame.time.get_ticks()
        self.final_seconds = max(0.0, (self.finished_ms - self.start_ms) / 1000)

        # hand the result to the app, storage will hook in there later
        self.result = build_result(
            self.board, GameMode(self.mode), Difficulty(self.preset),
            self.final_seconds)

        # only competitive modes write to stats, practice/puzzle are recreational
        if GameMode(self.mode) in TRACKED_GAME_MODES:
            self.app.on_game_finished(self.result)

    def elapsed_seconds(self):
        # timer display value, capped at 999 to match the 3 digit counter
        if self.start_ms is None:
            return 0
        end = self.finished_ms if self.finished_ms is not None else pygame.time.get_ticks()
        if self.board.state == BoardState.PLAYING:
            self.final_seconds = (end - self.start_ms) / 1000
        return min(999, int(self.final_seconds))

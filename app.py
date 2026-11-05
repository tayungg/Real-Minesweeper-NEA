import pygame

from screens.menu_screen import MenuScreen
from screens.game_screen import GameScreen
from screens.settings_screen import SettingsScreen
from screens.stats_screen import StatsScreen
from settings import Settings

DEFAULT_WINDOW = (1280, 720)


class App:
    # Controls main loop, currently active screen, and switching between screens

    def __init__(self, screen_size=DEFAULT_WINDOW):
        pygame.init()
        pygame.display.set_caption("Minesweeper")
        self.windowed_size = screen_size
        self.settings = Settings()
        self.settings.load()
        self.screen = self.apply_display()
        self.clock = pygame.time.Clock()
        self.running = True
        self.MenuScreen = MenuScreen(self)  # Store the MenuScreen instance for switching back
        self.GameScreen = GameScreen(self)  # Store the GameScreen instance for switching back
        self.SettingsScreen = SettingsScreen(self)  # Create the SettingsScreen instance
        self.StatsScreen = StatsScreen(self)  # Create the StatsScreen instance
        self.active_screen = self.MenuScreen
        self.last_Screen = self.MenuScreen
        self.last_result = None

        self.screen_borders = self._borders()

    def on_game_finished(self, result):
        """Single sink for finished games.

        The database/stats layer will be called from here later; the game
        screen deliberately knows nothing about storage.
        """
        self.last_result = result

    def _borders(self):
        width, height = self.screen_size
        return {"top": 0, "bottom": height, "left": 0, "right": width}

    def apply_display(self):
        # Resizable windowed mode; fullscreen uses the desktop resolution.
        if self.settings["fullscreen"]:
            self.screen = pygame.display.set_mode((0, 0), pygame.FULLSCREEN)
        else:
            self.screen = pygame.display.set_mode(self.windowed_size, pygame.RESIZABLE)
            self.windowed_size = self.screen.get_size()
        self.screen_size = self.screen.get_size()
        return self.screen

    def on_setting_changed(self, key):
        if key == "fullscreen":
            is_full = bool(self.screen.get_flags() & pygame.FULLSCREEN)
            if is_full != bool(self.settings["fullscreen"]):
                self.apply_display()
                self.screen_borders = self._borders()
                self.active_screen.on_resize()
        self.settings.save()

    def handle_resize(self):
        """The display surface is resized by SDL automatically, so we only need
        to pick up the new size and let the active screen re-layout. Calling
        set_mode() here would recreate the window on every drag event, which
        makes resizing feel broken (especially on Wayland)."""
        if self.settings["fullscreen"]:
            return
        self.screen = pygame.display.get_surface()
        self.screen_size = self.screen.get_size()
        self.windowed_size = self.screen_size
        self.screen_borders = self._borders()
        self.active_screen.on_resize()

    def check_resize(self):
        """Poll for a size change in case the platform didn't send an event."""
        if self.screen.get_size() != self.screen_size:
            self.handle_resize()

    def minimize(self):
        """Iconify the window (same as the OS minimize button)."""
        if self.screen.get_flags() & pygame.FULLSCREEN:
            return
        try:
            pygame.display.iconify()
        except pygame.error:
            pass  # some window managers/drivers don't support iconify

    def quit(self):
        self.running = False

    def handle_global_event(self, event):
        """App-wide shortcuts and window events. Returns True if consumed."""
        if event.type in (pygame.VIDEORESIZE, pygame.WINDOWSIZECHANGED, pygame.WINDOWRESIZED):
            self.handle_resize()
            return True
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_F11 or (
                event.key == pygame.K_RETURN and event.mod & pygame.KMOD_ALT
            ):
                self.settings.set("fullscreen", not self.settings["fullscreen"])
                self.on_setting_changed("fullscreen")
                return True
            if event.key == pygame.K_F10 or (
                event.key == pygame.K_m and event.mod & pygame.KMOD_CTRL
            ):
                self.minimize()
                return True
            if event.key == pygame.K_ESCAPE and self.active_screen is not self.MenuScreen:
                self.go_to_menu()
                return True
            if event.key == pygame.K_q and event.mod & pygame.KMOD_CTRL:
                self.running = False
                return True
        return False

    def switch_to(self, screen):
        self.active_screen = screen
        screen.on_enter()

    def run(self):
        while self.running:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    self.running = False
                elif self.handle_global_event(event):
                    continue
                else:
                    self.active_screen.handle_event(event)  # passes event handling to the active screen

            # Some platforms/window managers resize the surface without sending
            # a resize event, so poll it as a fallback.
            self.check_resize()

            self.active_screen.update()

            self.screen.fill("#1A1A1A")
            self.active_screen.draw(self.screen)
            pygame.display.flip()
            self.clock.tick(60)

        pygame.quit()

    def go_to_menu(self):
        self.last_Screen = self.active_screen
        self.switch_to(self.MenuScreen)

    def go_to_settings(self):
        self.last_Screen = self.active_screen
        self.switch_to(self.SettingsScreen)

    def go_to_stats(self):
        self.last_Screen = self.active_screen
        self.switch_to(self.StatsScreen)

    def go_to_game(self):
        self.last_Screen = self.active_screen
        self.switch_to(self.GameScreen)

    def go_back(self):
        self.switch_to(self.last_Screen)

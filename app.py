import pygame

from screens.menu_screen import MenuScreen
from screens.game_screen import GameScreen
from screens.settings_screen import SettingsScreen
from screens.stats_screen import StatsScreen
from settings import Settings


class App:
    #Controls main loop, currently active screen, and switching between screens

    def __init__(self, screen_size=(1280, 720)):
        pygame.init()
        pygame.display.set_caption("Minesweeper")
        self.screen_size = screen_size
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

        self.screen_borders = {
            "top": 0,
            "bottom": self.screen_size[1],
            "left": 0,
            "right": self.screen_size[0],
        }

    def apply_display(self):
        #always SCALED so fullscreen can be toggled later without recreating the window
        flags = pygame.SCALED
        if self.settings["fullscreen"]:
            flags |= pygame.FULLSCREEN
        self.screen = pygame.display.set_mode(self.screen_size, flags)
        return self.screen

    def on_setting_changed(self, key):
        if key == "fullscreen":
            is_full = bool(self.screen.get_flags() & pygame.FULLSCREEN)
            if is_full != self.settings["fullscreen"]:
                try:
                    pygame.display.toggle_fullscreen()
                except pygame.error:
                    #couldn't switch: keep the setting in step with reality
                    self.settings.set("fullscreen", is_full)
        self.settings.save()

    def switch_to(self, screen):
        self.active_screen = screen
        screen.on_enter()

    def run(self):
        while self.running:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    self.running = False
                self.active_screen.handle_event(event) #passes event handling to the active screen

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

import pygame

from screens.base_screen import Screen
from screens.button import Button


class MenuScreen(Screen):
    def __init__(self, app):
        super().__init__(app)
        self.font = pygame.font.Font(None, 48)
        self.start_button = pygame.Rect(490, 350, 300, 70)
        self.settings_button = pygame.Rect(490, 450, 300, 70)
        self.stats_button = pygame.Rect(490, 550, 300, 70)

        buttonbg = "white"
        textcolour = "black"
        selectcolour = "#303030"
        self.buttons = [
            Button(self.start_button, "Start", self.font, self.app.go_to_game, buttonbg, textcolour, selectcolour),
            Button(self.settings_button, "Settings", self.font, self.app.go_to_settings, buttonbg, textcolour, selectcolour),
            Button(self.stats_button, "Stats", self.font, self.app.go_to_stats, buttonbg, textcolour, selectcolour),

        ]

    def handle_event(self, event):
        if event.type == pygame.MOUSEBUTTONUP and event.button == 1:
            for button in self.buttons:
                if button.handle_event(event):
                    break


    def draw_button(self, surface, rect, label, bg_colour, text_colour):
            pygame.draw.rect(surface, bg_colour, rect, border_radius=8)
            text = self.font.render(label, True, text_colour)
            surface.blit(text, text.get_rect(center=rect.center))


    def draw(self, surface):
        title = self.font.render("MINESWEEPER", True, "white")
        subtitle = self.font.render("hello", True, "white")
        surface.blit(title, title.get_rect(center=(640, 250)))
        surface.blit(subtitle, subtitle.get_rect(center=(640, 310)))

        for button in self.buttons:
            button.draw(surface)

    #button click handlers
    def start_game(self):
        from screens.game_screen import GameScreen
        self.app.switch_to(GameScreen(self.app))

    def open_settings(self):
        from screens.settings_screen import SettingsScreen
        self.app.switch_to(SettingsScreen(self.app))

    def open_stats(self):
        from screens.stats_screen import StatsScreen
        self.app.switch_to(StatsScreen(self.app))



    
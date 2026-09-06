import pygame

from screens.base_screen import Screen
from screens.game_screen import GameScreen


class MenuScreen(Screen):
    def __init__(self, app):
        super().__init__(app)
        self.font = pygame.font.Font(None, 48)
        self.start_button = pygame.Rect(490, 350, 300, 70)
        self.settings_button = pygame.Rect(490, 450, 300, 70)
        self.stats_button = pygame.Rect(490, 550, 300, 70)


    def handle_event(self, event):
        if event.type == pygame.MOUSEBUTTONUP and event.button == 1:
            if self.start_button.collidepoint(event.pos):
                self.app.switch_to(GameScreen(self.app))
            elif self.settings_button.collidepoint(event.pos):
                # Handle settings button click
                pass
            elif self.stats_button.collidepoint(event.pos):
                # Handle stats button click
                pass


    def draw_button(self, surface, rect, label, bg_colour, text_colour):
            pygame.draw.rect(surface, bg_colour, rect, border_radius=8)
            text = self.font.render(label, True, text_colour)
            surface.blit(text, text.get_rect(center=rect.center))


    def draw(self, surface):
        title = self.font.render("MINESWEEPER", True, "white")
        subtitle = self.font.render("hello", True, "white")
        surface.blit(title, title.get_rect(center=(640, 250)))
        surface.blit(subtitle, subtitle.get_rect(center=(640, 310)))

        self.draw_button(surface, self.start_button, "Start", "green", "white")
        self.draw_button(surface, self.settings_button, "Settings", "white", "purple")
        self.draw_button(surface, self.stats_button, "Stat viewer", "white", "purple")


    
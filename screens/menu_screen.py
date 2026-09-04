import pygame

from screens.base_screen import Screen
from screens.game_screen import GameScreen


class MenuScreen(Screen):
    def __init__(self, app):
        super().__init__(app)
        self.font = pygame.font.Font(None, 48)
        self.button_rect = pygame.Rect(490, 350, 300, 70)

    def handle_event(self, event):
        if event.type == pygame.MOUSEBUTTONUP and event.button == 1:
            if self.button_rect.collidepoint(event.pos):
                self.app.switch_to(GameScreen(self.app))

    def draw(self, surface):
        title = self.font.render("MINESWEEPER", True, "white")
        subtitle = self.font.render("Ready to play?", True, "white")
        surface.blit(title, title.get_rect(center=(640, 250)))
        surface.blit(subtitle, subtitle.get_rect(center=(640, 310)))

        pygame.draw.rect(surface, "white", self.button_rect, border_radius=8)
        button_text = self.font.render("Start game", True, "purple")
        surface.blit(button_text, button_text.get_rect(center=self.button_rect.center))

import pygame
from screens.base_screen import Screen
from screens.menu_screen import MenuScreen
from screens.button import Button

class SettingsScreen(Screen):
    def __init__(self, app):
        super().__init__(app)
        self.app = app
        self.font = pygame.font.Font(None, 36)

        buttonbg = "#1A1A1A"
        textcolour = "#FFFFFF"
        selectcolour = "#303030"

        self.buttons = [
            Button(pygame.Rect(490, 350, 300, 70), "Back", self.font, self.app.go_back, buttonbg, textcolour, selectcolour),
        ]

    def draw(self, surface):
            title = self.font.render("Settings", True, "white")
            surface.blit(title, title.get_rect(center=(640, 250)))
    
            for button in self.buttons:
                button.draw(surface)

    def handle_event(self, event):
        if event.type == pygame.MOUSEBUTTONUP and event.button == 1:
            for button in self.buttons:
                if button.handle_event(event):
                    break

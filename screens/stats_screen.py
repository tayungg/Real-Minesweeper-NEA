import pygame

from screens.base_screen import Screen
from screens.CommonObjects import Button


class StatsScreen(Screen):
    # placeholder stats page, real numbers will come from the database later
    def __init__(self, app):
        super().__init__(app)
        self.font = pygame.font.Font(None, 48)
        self.body_font = pygame.font.Font(None, 30)

        buttonbg = "#1A1A1A"
        textcolour = "#FFFFFF"
        selectcolour = "#303030"
        self.buttons = [
            Button(pygame.Rect(0, 0, 0, 0), "Back", self.font, self.app.go_back,
                   buttonbg, textcolour, selectcolour),
        ]
        self.layout()

    def layout(self):
        # back button at the bottom, title near the top
        width, height = self.app.screen.get_size()
        self.buttons[0].place((width - 300) // 2, height - 110, 300, 70)
        self.title_center = (width // 2, 120)

    def handle_event(self, event):
        # only the back button, nothing else to click here yet
        if event.type == pygame.MOUSEBUTTONUP and event.button == 1:
            for button in self.buttons:
                if button.handle_event(event):
                    break

    def draw(self, surface):
        # TODO: replace the "no games" message with real recorded stats
        title = self.font.render("Stats", True, "white")
        surface.blit(title, title.get_rect(center=self.title_center))

        message = self.body_font.render("No games recorded yet.", True, "#888888")
        surface.blit(message, message.get_rect(center=(surface.get_width() // 2,
                                                       surface.get_height() // 2)))

        for button in self.buttons:
            button.draw(surface)

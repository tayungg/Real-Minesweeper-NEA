#menu_screen.py
import pygame

from screens.base_screen import Screen
from screens.CommonObjects import Button, Slider


class MenuScreen(Screen):
    # title screen with start/settings/stats and the tiny window controls
    def __init__(self, app):
        super().__init__(app)
        self.title_font = pygame.font.Font(None, 72)
        self.font = pygame.font.Font(None, 40)
        self.small_font = pygame.font.Font(None, 26)

        buttonbg = "white"
        textcolour = "black"
        selectcolour = "#303030"



        self.buttons = [
            Button(pygame.Rect(0, 0, 0, 0), "Start", self.font, self.app.go_to_game,
                   buttonbg, textcolour, selectcolour),
            Button(pygame.Rect(0, 0, 0, 0), "Settings", self.font, self.app.go_to_settings,
                   buttonbg, textcolour, selectcolour),
            Button(pygame.Rect(0, 0, 0, 0), "Stats", self.font, self.app.go_to_stats,
                   buttonbg, textcolour, selectcolour),
        ]
        self.window_buttons = [
            Button(pygame.Rect(0, 0, 0, 0), "Minimize", self.small_font, self.app.minimize,
                   "#1A1A1A", "#AAAAAA", selectcolour),
            Button(pygame.Rect(0, 0, 0, 0), "Quit", self.small_font, self.app.quit,
                   "#1A1A1A", "#AAAAAA", selectcolour),
        ]
        self.layout()

    def layout(self):
        # centre the main button stack, shrink it if the window is narrow
        width, height = self.app.screen.get_size()
        button_width = min(360, max(140, width - 80))
        button_height = 64
        gap = 20
        block_height = len(self.buttons) * button_height + (len(self.buttons) - 1) * gap
        x = (width - button_width) // 2
        y = max(height // 2 - block_height // 2 + 60, 300)

        for button in self.buttons:
            button.place(x, y, button_width, button_height)
            y += button_height + gap



        self.title_center = (width // 2, max(110, y - block_height - 150))
        self.subtitle_center = (width // 2, self.title_center[1] + 62)

        # small window controls in the top-right corner
        small_w, small_h = 96, 32
        total = len(self.window_buttons) * small_w + (len(self.window_buttons) - 1) * 8
        bx = width - 16 - total
        for button in self.window_buttons:
            button.place(bx, 16, small_w, small_h)
            bx += small_w + 8

    def handle_event(self, event):
        # only clicks, and stop at the first button that handles it
        if event.type == pygame.MOUSEBUTTONUP and event.button == 1:
            for button in self.window_buttons + self.buttons:
                if button.handle_event(event):
                    break


    def draw(self, surface):
        # NOTE: subtitle is a placeholder/joke string, swap it out later
        title = self.title_font.render("MINESWEEPER", True, "white")
        subtitle = self.font.render("aaaaaaaaaaaaa4325gq", True, "red")
        surface.blit(title, title.get_rect(center=self.title_center))
        surface.blit(subtitle, subtitle.get_rect(center=self.subtitle_center))

        for button in self.buttons:
            button.draw(surface)
        for button in self.window_buttons:
            button.draw(surface)




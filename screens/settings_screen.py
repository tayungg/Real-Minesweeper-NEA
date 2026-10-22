import pygame

from screens.base_screen import Screen
from screens.button import Button
from settings import SCHEMA

BG = "#1A1A1A"
FG = "#FFFFFF"
HOVER = "#303030"
ROW_H = 50
LABEL_X = 400
CONTROL_X = 740


class SettingsScreen(Screen):
    def __init__(self, app):
        super().__init__(app)
        self.settings = app.settings
        self.font = pygame.font.Font(None, 36)
        self.header_font = pygame.font.Font(None, 28)

        self.rows = []      # (setting, y, [buttons])
        self.headers = []   # (text, y)
        y = 110
        section = None
        for s in SCHEMA:
            if s.section != section:
                section = s.section
                self.headers.append((section, y))
                y += 40
            self.rows.append((s, y, self.make_controls(s, y)))
            y += ROW_H

        self.back_button = Button(pygame.Rect(490, 620, 300, 60), "Back", self.font,
                                  self.app.go_back, BG, FG, HOVER)

    def make_controls(self, s, y):
        if s.kind == "toggle":
            return [Button(pygame.Rect(CONTROL_X, y, 140, 40), "", self.font,
                           lambda s=s: self.change(s.key, not self.settings[s.key]),
                           BG, FG, HOVER)]
        return [
            Button(pygame.Rect(CONTROL_X, y, 40, 40), "-", self.font,
                   lambda s=s: self.nudge(s, -1), BG, FG, HOVER),
            Button(pygame.Rect(CONTROL_X + 160, y, 40, 40), "+", self.font,
                   lambda s=s: self.nudge(s, +1), BG, FG, HOVER),
        ]

    def nudge(self, s, direction):
        #shift-click changes the value 10x faster
        multiplier = 10 if pygame.key.get_mods() & pygame.KMOD_SHIFT else 1
        self.change(s.key, self.settings[s.key] + direction * s.step * multiplier)

    def change(self, key, value):
        self.settings.set(key, value)
        self.app.on_setting_changed(key)

    def handle_event(self, event):
        if event.type != pygame.MOUSEBUTTONUP or event.button != 1:
            return
        if self.back_button.handle_event(event):
            return
        for _, _, buttons in self.rows:
            for button in buttons:
                if button.handle_event(event):
                    return

    def draw(self, surface):
        title = self.font.render("Settings", True, FG)
        surface.blit(title, title.get_rect(center=(640, 60)))

        for text, y in self.headers:
            header = self.header_font.render(text.upper(), True, "#888888")
            surface.blit(header, (LABEL_X, y + 5))

        for s, y, buttons in self.rows:
            label = self.font.render(s.label, True, FG)
            surface.blit(label, label.get_rect(midleft=(LABEL_X, y + 20)))
            value = self.settings[s.key]
            if s.kind == "toggle":
                buttons[0].label = "On" if value else "Off"
            else:
                text = self.font.render(str(value), True, FG)
                surface.blit(text, text.get_rect(center=(CONTROL_X + 100, y + 20)))
            for button in buttons:
                button.draw(surface)

        self.back_button.draw(surface)

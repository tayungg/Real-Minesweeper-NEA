import pygame

from screens.base_screen import Screen
from screens.CommonObjects import Button
from settings import SCHEMA

BG = "#1A1A1A"
FG = "#FFFFFF"
HOVER = "#303030"
ROW_H = 50
CONTENT_W = 620


class SettingsScreen(Screen):
    # builds itself from settings.SCHEMA, so new settings need no changes here
    def __init__(self, app):
        super().__init__(app)
        self.settings = app.settings
        self.font = pygame.font.Font(None, 36)
        self.header_font = pygame.font.Font(None, 28)

        self.rows = []      # (setting, y, [buttons])
        self.headers = []   # (text, y)
        y = 0
        section = None
        # walk the schema, inserting a header whenever the section changes
        for s in SCHEMA:
            if s.section != section:
                section = s.section
                self.headers.append((section, y))
                y += 40
            self.rows.append((s, y, self.make_controls(s)))
            y += ROW_H

        self.back_button = Button(pygame.Rect(0, 0, 0, 0), "Back", self.font,
                                  self.app.go_back, BG, FG, HOVER)
        self.layout()

    def make_controls(self, s):
        # toggles get one on/off button, steppers get a - and a +
        if s.kind == "toggle":
            return [Button(pygame.Rect(0, 0, 0, 0), "", self.font,
                           lambda s=s: self.change(s.key, not self.settings[s.key]),
                           BG, FG, HOVER)]
        return [
            Button(pygame.Rect(0, 0, 0, 0), "-", self.font,
                   lambda s=s: self.nudge(s, -1), BG, FG, HOVER),
            Button(pygame.Rect(0, 0, 0, 0), "+", self.font,
                   lambda s=s: self.nudge(s, +1), BG, FG, HOVER),
        ]

    def layout(self):
        # keep the label/value rows centred, controls right-aligned
        width, height = self.app.screen.get_size()
        content_w = max(280, min(CONTENT_W, width - 40))
        self.label_x = (width - content_w) // 2
        self.control_x = self.label_x + content_w - 260
        self.top_y = 110

        for s, y, buttons in self.rows:
            real_y = self.top_y + y
            if s.kind == "toggle":
                buttons[0].place(self.control_x, real_y, 140, 40)
            else:
                buttons[0].place(self.control_x, real_y, 40, 40)
                buttons[1].place(self.control_x + 160, real_y, 40, 40)

        self.back_button.place((width - 300) // 2, height - 76, 300, 56)

    def nudge(self, s, direction):
        # shift-click changes the value 10x faster
        multiplier = 10 if pygame.key.get_mods() & pygame.KMOD_SHIFT else 1
        self.change(s.key, self.settings[s.key] + direction * s.step * multiplier)

    def change(self, key, value):
        # settings handles clamping/validation, then the app reacts (fullscreen etc)
        self.settings.set(key, value)
        self.app.on_setting_changed(key)

    def handle_event(self, event):
        # back button first so it cant be blocked by a row control
        if event.type != pygame.MOUSEBUTTONUP or event.button != 1:
            return
        if self.back_button.handle_event(event):
            return
        for _, _, buttons in self.rows:
            for button in buttons:
                if button.handle_event(event):
                    return

    def draw(self, surface):
        # title then section headers then each setting row
        title = self.font.render("Settings", True, FG)
        surface.blit(title, title.get_rect(center=(surface.get_width() // 2, 55)))

        for text, y in self.headers:
            header = self.header_font.render(text.upper(), True, "#888888")
            surface.blit(header, (self.label_x, self.top_y + y + 5))

        for s, y, buttons in self.rows:
            real_y = self.top_y + y
            label = self.font.render(s.label, True, FG)
            surface.blit(label, label.get_rect(midleft=(self.label_x, real_y + 20)))
            value = self.settings[s.key]
            if s.kind == "toggle":
                buttons[0].label = "On" if value else "Off"
            else:
                text = self.font.render(str(value), True, FG)
                surface.blit(text, text.get_rect(center=(self.control_x + 100, real_y + 20)))
            for button in buttons:
                button.draw(surface)

        self.back_button.draw(surface)

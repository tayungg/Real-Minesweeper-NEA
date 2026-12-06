import pygame


class Button:
    # tiny clickable rectangle used all over the UI
    def __init__(self, rect, label, font, on_click, bg_colour, text_colour, selected_colour, scale=1.0):
        self.rect = pygame.Rect(rect)
        self.label = label
        self.font = font
        self.on_click = on_click  # callback fired on left click
        self.bg_colour = bg_colour
        self.text_colour = text_colour
        self.selected_colour = selected_colour
        self.scale = scale  # Scale factor

    def place(self, x, y, width=None, height=None):
        """Move (and optionally resize) the button during a layout pass."""
        self.rect.topleft = (int(x), int(y))
        if width is not None:
            self.rect.width = int(width)
        if height is not None:
            self.rect.height = int(height)

    def handle_event(self, event):
        # fire on left mouse up inside the rect, return True so callers stop
        if event.type == pygame.MOUSEBUTTONUP and event.button == 1:
            if self.rect.collidepoint(event.pos):
                self.on_click()
                return True
        return False

    def draw(self, surface, selected=False):
        # hover swaps the bg for the selected colour
        hovered = self.rect.collidepoint(pygame.mouse.get_pos())
        colour = self.selected_colour if hovered else self.bg_colour
        pygame.draw.rect(surface, colour, self.rect, border_radius=6)

        self.font.set_bold(selected)          # bold only while rendering this button
        text = self.font.render(self.label, True, self.text_colour)
        self.font.set_bold(False)

        surface.blit(text, text.get_rect(center=self.rect.center))

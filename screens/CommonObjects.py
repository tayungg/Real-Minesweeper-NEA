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




class Slider():
    def __init__(self, label, font, pos: tuple, size: tuple, button_width: int, initial_val: float, min: int, max: int, bg_colour="white", button_colour="blue", text_colour="black"):
        self.label = label
        self.font = font
        self.pos = pos
        self.size = size
        self.button_width = button_width
        self.dragging = False

        self.bg_colour = bg_colour
        self.button_colour = button_colour
        self.text_colour = text_colour
        
        self.slider_left_pos = self.pos[0] - (size[0]//2)
        self.slider_right_pos = self.pos[0] + (size[0]//2)
        self.slider_top_pos = self.pos[1] - (size[1]//2)

        self.max = max
        self.min = min
        
        # in percentages
        # defines where slider starts
        #centred
        self.inital_val = (self.slider_right_pos-self.slider_left_pos)*initial_val

        self.container_rect = pygame.Rect(self.slider_left_pos, self.slider_top_pos, self.size[0], self.size[1])
        self.button_rect = pygame.Rect(self.slider_left_pos + self.inital_val - (self.button_width//2), self.slider_top_pos, self.button_width, self.size[1])


    def handle_event(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if self.container_rect.collidepoint(event.pos):
                self.dragging = True
                self.button_rect.centerx = event.pos[0]
                return True 
            
        elif event.type == pygame.MOUSEBUTTONUP and event.button == 1:
            if self.dragging:
                self.dragging = False
                return True

        elif event.type == pygame.MOUSEMOTION and self.dragging:
            min_x = self.slider_left_pos
            max_x = self.slider_right_pos
            self.button_rect.centerx = max(min_x, min(event.pos[0], max_x))
            return True
        return False


    def draw(self, surface, text):
        pygame.draw.rect(surface, self.bg_colour, self.container_rect)
        pygame.draw.rect(surface, self.button_colour, self.button_rect)

        title = self.font.render(self.label)
        
        return


    def get_value(self):
        val_range = self.slider_right_pos - self.slider_left_pos
        button_val = self.button_rect.centerx - self.slider_left_pos

        return (button_val/val_range)*(self.max-self.min)+self.min









def test():
    pygame.init()
    screen = pygame.display.set_mode((1280, 720))
    running = True
    clock = pygame.time.Clock()

    #objects
    # Slider(pos, size, button_width, initial_val, min, max, bg_colour, button_colour)
    test_slider = Slider("Mine Density", None, (200,200), (200,30), 10, 0, 0, 100, "yellow", "red")
    #test_button = Button()

    while running:
        #event handling
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False 
                break

            test_slider.handle_event(event)
                

        screen.fill("purple")
        # RENDER ------------
        
        test_slider.draw(screen)
        print(test_slider.get_value())

        




        #--------------
        pygame.display.flip()
        clock.tick(60)
    pygame.quit
        

            
    



if __name__ == "__main__":
    test()
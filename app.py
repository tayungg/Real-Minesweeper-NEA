import pygame

from screens.menu_screen import MenuScreen


class App:
    #Controls main loop, currently active screen, and switching between screens

    def __init__(self, screen_size=(1280, 720)):
        pygame.init()
        self.screen_size = screen_size
        self.screen = pygame.display.set_mode(screen_size)
        pygame.display.set_caption("Minesweeper")
        self.clock = pygame.time.Clock()
        self.running = True
        self.active_screen = MenuScreen(self)

    def switch_to(self, screen):
        self.active_screen = screen

    def run(self):
        while self.running:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    self.running = False
                self.active_screen.handle_event(event) #passes event handling to the active screen

            self.active_screen.update()

            self.screen.fill("grey")
            self.active_screen.draw(self.screen)
            pygame.display.flip()
            self.clock.tick(60)

        pygame.quit()

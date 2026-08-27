# Example file showing a circle moving on screen
import pygame

board = [[0 for _ in range(10)] for _ in range(10)]
for i in board:
    print(i)

size = (50,50)

# pygame setup
pygame.init()
screen = pygame.display.set_mode((1280, 720))
clock = pygame.time.Clock()
running = True

while running:
    # poll for events
    # pygame.QUIT event means the user clicked X to close your window
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

    # fill the screen with a color to wipe away anything from last frame
    screen.fill("white")

    for row in range(0, len(board)):
        pos = (0, row * size[1])
        for tile in board[row]:
            pygame.draw.rect(screen, "black", (pos[0], pos[1], size[0], size[1]), 1)
            pos = (pos[0] + size[0], pos[1])


    # flip() the display to put your work on screen
    pygame.display.flip()


pygame.quit()
from pathlib import Path
import pygame
from board import Board
from enum import Enum, auto


class GameState(Enum): #states of the game 
    MENU = auto()
    PLAYING = auto()
    GAME_OVER = auto()
    WON = auto()

class Game:
    """Pygame presentation and input controller for a Minesweeper board."""

    def __init__(
        self,
        width=10,
        height=10,
        mine_count=99,
        screen_size=(1280, 720),
        board_offset=(200, 200),
        cell_size=32,
    ):
        self.state = GameState.MENU
        self.running = True
        self.board = Board(width, height, mine_count)
        self.board.generate_board()
        self.board_offset = board_offset
        self.cell_size = cell_size
        self.screen_size = screen_size
        self.images = self._load_images()

    def _load_images(self):
        asset_dir = Path(__file__).resolve().parent / "assets"
        images = {
            "blank": pygame.image.load(asset_dir / "blank.png"),
            "flag": pygame.image.load(asset_dir / "flag.png"),
            "mine_end": pygame.image.load(asset_dir / "mine_end.png"),
        }
        for number in range(9):
            images[number] = pygame.image.load(asset_dir / f"{number}.png")
        return {
            key: pygame.transform.scale(image, (self.cell_size, self.cell_size))
            for key, image in images.items()
        }

    def cell_from_position(self, position):
        x = (position[0] - self.board_offset[0]) // self.cell_size
        y = (position[1] - self.board_offset[1]) // self.cell_size
        return self.board.cell_at(x, y)

    # draws out a board using icons and blit
    def draw_board(self, screen, hovered_cell):
        for row in self.board.board:
            for cell in row:
                if cell.revealed:
                    if cell.mine:
                        image = self.images["mine_end"]
                    else:
                        image = self.images[cell.number]
                elif cell.flagged:
                    image = self.images["flag"]
                elif cell is hovered_cell:
                    image = self.images[0]
                else:
                    image = self.images["blank"]

                position = (self.board_offset[0] + cell.x * self.cell_size,
                            self.board_offset[1] + cell.y * self.cell_size,)
                screen.blit(image, position)

    def event_handler(self):
        left_click = right_click = None

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False

            elif event.type == pygame.MOUSEBUTTONUP:
                if event.button == 1:
                    left_click = event.pos
                elif event.button == 3:
                    right_click = event.pos

        #actions for when minesweeper active
        if self.state == GameState.PLAYING: 
            if left_click is not None:
                cell = self.cell_from_position(left_click)
                if cell is not None: 
                    if self.board.firstClick:
                        self.board.check_firstclick(cell.x, cell.y)
                    if not cell.flagged and not cell.revealed:
                        hit = self.board.reveal(cell.x, cell.y)
                        if hit is not None and hit.mine:
                            self.board.reveal_mines()
                            self.state = GameState.GAME_OVER
                        elif self.board.is_won():
                            self.state = GameState.WON
                
            if right_click is not None:
                cell = self.cell_from_position(right_click)
                if cell is not None:
                    self.board.toggle_flag(cell.x, cell.y)

        elif self.state == GameState.GAME_OVER or self.state == GameState.WON  or self.state == GameState.MENU:
             if left_click is not None: #and self.button_rect.collidepoint(left_click):
                 #if self.state == GameState.MENU:
                     self.board.reset()
                     self.state = GameState.PLAYING



    def run(self):
        pygame.init()
        screen = pygame.display.set_mode(self.screen_size)
        clock = pygame.time.Clock()
        hovered_cell = None

        while self.running:
            #EVENT LOOP
            self.event_handler()

            hovered_cell = None
            if pygame.mouse.get_pressed()[0]:
                hovered_cell = self.cell_from_position(pygame.mouse.get_pos())
                if hovered_cell is not None and (hovered_cell.revealed or hovered_cell.flagged):
                    hovered_cell = None

            screen.fill("purple")
            self.draw_board(screen, hovered_cell)
            pygame.display.flip()
            clock.tick(60)

        pygame.quit()


if __name__ == "__main__":
    Game().run()

from pathlib import Path

import pygame

from board import Board


class Game:
    """Pygame presentation and input controller for a Minesweeper board."""

    def __init__(
        self,
        width=10,
        height=10,
        mine_count=20,
        screen_size=(1280, 720),
        board_offset=(200, 200),
        cell_size=32,
    ):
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

    def draw_board(self, screen, hovered_cell=None):
        for row in self.board.board:
            for cell in row:
                if cell.revealed:
                    image = self.images["mine_end"] if cell.mine else self.images[cell.number]
                elif cell.flagged:
                    image = self.images["flag"]
                elif cell is hovered_cell:
                    image = self.images[0]
                else:
                    image = self.images["blank"]

                position = (
                    self.board_offset[0] + cell.x * self.cell_size,
                    self.board_offset[1] + cell.y * self.cell_size,
                )
                screen.blit(image, position)

    def run(self):
        pygame.init()
        screen = pygame.display.set_mode(self.screen_size)
        clock = pygame.time.Clock()
        running = True
        hovered_cell = None

        while running:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False
                elif event.type == pygame.MOUSEBUTTONUP:
                    cell = self.cell_from_position(event.pos)
                    if cell is not None:
                        if event.button == 1:
                            self.board.reveal(cell.x, cell.y)
                        elif event.button == 3:
                            self.board.toggle_flag(cell.x, cell.y)

            hovered_cell = None
            if pygame.mouse.get_pressed()[0]:
                hovered_cell = self.cell_from_position(pygame.mouse.get_pos())
                if hovered_cell is not None and (
                    hovered_cell.revealed or hovered_cell.flagged
                ):
                    hovered_cell = None

            screen.fill("purple")
            self.draw_board(screen, hovered_cell)
            pygame.display.flip()
            clock.tick(60)

        pygame.quit()


if __name__ == "__main__":
    Game().run()

"""Tests for the game mode generators and first-click rules."""
import unittest

from board import Board, BoardState
from config import GAMEMODES, GameMode, TRACKED_GAME_MODES
from csp_solver import find_move, make_move


def solver_wins_without_guessing(board):
    # run the solver on a copy (via snapshot/restore) and report if it wins
    snapshot = board.snapshot()
    while board.state == BoardState.PLAYING:
        move = find_move(board)
        if move is None or move[0] == "guess":
            break
        make_move(board, move)
    won = board.state == BoardState.WON
    board.restore(snapshot)
    return won


class FirstClickModeTests(unittest.TestCase):
    def test_practice_opens_a_3x3_safe_area(self):
        board = GAMEMODES[GameMode.PRACTICE](9, 9, 10, 4, 4)

        for nx, ny in [(4, 4), *board.neighbours(4, 4)]:
            cell = board.cell_at(nx, ny)
            self.assertFalse(cell.mine)
            self.assertTrue(cell.revealed)

        self.assertEqual(len(board.mines), 10)

    def test_classic_clicked_cell_is_safe(self):
        board = GAMEMODES[GameMode.CLASSIC](9, 9, 10, 4, 4)

        self.assertFalse(board.cell_at(4, 4).mine)
        self.assertTrue(board.cell_at(4, 4).revealed)
        self.assertEqual(len(board.mines), 10)


class GeneratorTests(unittest.TestCase):
    def test_all_modes_build_a_board(self):
        for mode in GameMode:
            with self.subTest(mode=mode):
                board = GAMEMODES[mode](9, 9, 10, 4, 4)
                self.assertIsInstance(board, Board)
                self.assertFalse(board.firstClick)
                self.assertIn(board.state, (BoardState.PLAYING, BoardState.WON))

    def test_no_guessing_board_is_solvable(self):
        board = GAMEMODES[GameMode.NO_GUESSING](9, 9, 10, 4, 4)
        self.assertTrue(solver_wins_without_guessing(board))

    def test_puzzle_board_is_small_and_solvable(self):
        board = GAMEMODES[GameMode.PUZZLE](16, 16, 40, 4, 4)

        self.assertLessEqual(board.width, 8)
        self.assertLessEqual(board.height, 8)
        self.assertTrue(solver_wins_without_guessing(board))

    def test_only_competitive_modes_are_tracked(self):
        self.assertIn(GameMode.CLASSIC, TRACKED_GAME_MODES)
        self.assertIn(GameMode.NO_GUESSING, TRACKED_GAME_MODES)
        self.assertNotIn(GameMode.PRACTICE, TRACKED_GAME_MODES)
        self.assertNotIn(GameMode.PUZZLE, TRACKED_GAME_MODES)


if __name__ == "__main__":
    # direct run support, same as the other test files
    unittest.main()

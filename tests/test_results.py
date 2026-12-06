"""Tests for the finished-game result layer.

Run with:  python -m unittest discover -s tests -v
"""
import os
import unittest

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")

import pygame

from app import App
from board import Board, BoardState
from config import Difficulty, GameMode
from results import build_result


class GameResultTests(unittest.TestCase):
    # checks the result object copies board data correctly
    def test_build_result_snapshots_board(self):
        board = Board(9, 9, 10)
        board.generate_board(4, 4)
        board.reveal_check(4, 4)
        board.state = BoardState.WON

        result = build_result(board, GameMode.CLASSIC, Difficulty.BEGINNER, 12.5)

        self.assertEqual(result.mode, GameMode.CLASSIC)
        self.assertEqual(result.difficulty, Difficulty.BEGINNER)
        self.assertTrue(result.won)
        self.assertEqual(result.seconds, 12.5)
        self.assertEqual(result.revealed, board.revealed_safe)
        self.assertEqual(result.flags, board.flagged_count)
        self.assertEqual((result.width, result.height), (9, 9))
        self.assertEqual(result.mine_count, 10)

    def test_efficiency_never_divides_by_zero(self):
        # 0 second result shouldnt blow up
        board = Board(9, 9, 10)
        board.generate_board(4, 4)
        board.reveal_check(4, 4)
        result = build_result(board, GameMode.CLASSIC, Difficulty.BEGINNER, 0)

        self.assertGreater(result.efficiency, 0.0)

    def test_enum_values_match_display_names(self):
        self.assertEqual(Difficulty.CUSTOM, "Custom")
        self.assertEqual(GameMode.NO_GUESSING, "No Guessing")


class GameScreenResultTests(unittest.TestCase):
    # end-to-end: finishing a game should record exactly one result
    @classmethod
    def setUpClass(cls):
        cls.app = App((900, 600))
        cls.app.settings.set("fullscreen", False)
        cls.app.apply_display()

    @classmethod
    def tearDownClass(cls):
        pygame.quit()

    def setUp(self):
        # classic beginner game for each test
        self.game = self.app.GameScreen
        self.game.set_mode("Classic")
        self.game.set_preset("Beginner")
        self.game.new_game()
        self.app.last_result = None

    def force_win(self):
        # reveal every safe cell directly, bypassing normal click handling
        for row in self.game.board.board:
            for cell in row:
                if not cell.mine:
                    self.game.board.reveal_check(cell.x, cell.y)

    def test_no_result_before_a_game_starts(self):
        self.game.update()
        self.assertIsNone(self.game.result)
        self.assertIsNone(self.app.last_result)

    def test_win_records_result_once(self):
        # update() is called every frame, but the result must only be built once
        self.game.start_game(4, 4)
        self.force_win()
        self.assertEqual(self.game.board.state, BoardState.WON)

        self.game.update()
        result = self.game.result
        self.assertIsNotNone(result)
        self.assertTrue(result.won)
        self.assertEqual(result.mode, GameMode.CLASSIC)
        self.assertEqual(result.difficulty, Difficulty.BEGINNER)
        self.assertIs(self.app.last_result, result)

        finished = self.game.finished_ms
        self.game.update()
        self.assertIs(self.app.last_result, result)
        self.assertEqual(self.game.finished_ms, finished)

    def test_loss_records_result(self):
        self.game.start_game(4, 4)
        mine = next(cell for row in self.game.board.board for cell in row if cell.mine)
        self.game.board.reveal_check(mine.x, mine.y)
        self.assertEqual(self.game.board.state, BoardState.LOST)

        self.game.update()
        self.assertIsNotNone(self.game.result)
        self.assertFalse(self.game.result.won)

    def test_new_game_clears_result(self):
        self.game.start_game(4, 4)
        self.force_win()
        self.game.update()
        self.assertIsNotNone(self.game.result)

        self.game.new_game()
        self.assertIsNone(self.game.result)
        self.assertFalse(self.game.result_recorded)
        self.assertIsNone(self.game.finished_ms)

    def test_timer_freezes_at_game_over(self):
        # simulate 7 seconds having passed, then win
        self.game.start_game(4, 4)
        self.game.start_ms = pygame.time.get_ticks() - 7000
        self.force_win()
        self.game.update()

        frozen = self.game.elapsed_seconds()
        self.assertGreaterEqual(frozen, 7)
        self.game.start_ms -= 30_000  # pretend even more time passed
        self.assertEqual(self.game.elapsed_seconds(), frozen)


if __name__ == "__main__":
    # direct run support, same as the other test files
    unittest.main()

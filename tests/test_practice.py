"""Tests for Practice mode undo/redo history."""
import os
import unittest

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")

# headless pygame so tests run on CI / without a display
import pygame

from app import App
from board import BoardState
from config import GameMode


class PracticeHistoryTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        # build one shared app/window for all tests in this class
        cls.app = App((900, 600))
        cls.app.settings.set("fullscreen", False)
        cls.app.apply_display()

    @classmethod
    def tearDownClass(cls):
        pygame.quit()

    def setUp(self):
        # fresh practice game before each test
        self.game = self.app.GameScreen
        self.game.set_mode("Practice")
        self.game.set_preset("Beginner")
        self.game.new_game()
        self.game.start_game(4, 4)
        self.app.last_result = None

    def hidden_safe_cell(self):
        # any unrevealed non-mine cell, handy for making a move
        return next(cell for row in self.game.board.board for cell in row
                    if not cell.revealed and not cell.mine)

    def do_move(self, action):
        # wraps an action in the same history bookkeeping the screen uses
        entry = self.game.prepare_history()
        action()
        self.game.commit_history(entry)

    def test_history_only_enabled_in_practice(self):
        # practice allows undo...
        self.assertTrue(self.game.history_enabled())

        self.game.set_mode("Classic")
        self.game.start_game(4, 4)
        self.assertFalse(self.game.history_enabled())
        self.assertIsNone(self.game.prepare_history())

        entry = self.game.prepare_history()
        cell = self.hidden_safe_cell()
        self.game.board.toggle_flag(cell.x, cell.y)
        self.game.commit_history(entry)
        self.assertEqual(self.game.undo_stack, [])

    def test_undo_restores_board_and_redo_reapplies(self):
        cell = self.hidden_safe_cell()
        revealed_before = self.game.board.revealed_safe

        self.do_move(lambda: self.game.board.reveal_check(cell.x, cell.y))
        self.assertGreater(self.game.board.revealed_safe, revealed_before)
        self.assertEqual(len(self.game.undo_stack), 1)

        self.game.undo_action()
        self.assertFalse(cell.revealed)
        self.assertEqual(self.game.board.revealed_safe, revealed_before)
        self.assertEqual(len(self.game.undo_stack), 0)
        self.assertEqual(len(self.game.redo_stack), 1)

        self.game.redo_action()
        self.assertTrue(cell.revealed)
        self.assertGreater(self.game.board.revealed_safe, revealed_before)
        self.assertEqual(len(self.game.undo_stack), 1)
        self.assertEqual(len(self.game.redo_stack), 0)

    def test_undo_flag_restores_counter(self):
        cell = self.hidden_safe_cell()
        self.do_move(lambda: self.game.board.toggle_flag(cell.x, cell.y))
        self.assertTrue(cell.flagged)
        self.assertEqual(self.game.board.flagged_count, 1)

        self.game.undo_action()
        self.assertFalse(cell.flagged)
        self.assertEqual(self.game.board.flagged_count, 0)

    def test_undo_after_loss_returns_to_playing(self):
        mine = next(cell for row in self.game.board.board for cell in row if cell.mine)
        self.do_move(lambda: self.game.board.reveal_check(mine.x, mine.y))
        self.assertEqual(self.game.board.state, BoardState.LOST)

        self.game.update()
        self.assertIsNotNone(self.game.result)

        self.game.undo_action()
        self.assertEqual(self.game.board.state, BoardState.PLAYING)
        self.assertIsNone(self.game.result)
        self.assertFalse(self.game.result_recorded)
        self.assertIsNone(self.app.last_result)

    def test_classic_mode_rejects_undo_and_redo(self):
        self.game.set_mode("Classic")
        self.game.start_game(4, 4)
        cell = self.hidden_safe_cell()
        self.game.board.reveal_check(cell.x, cell.y)

        self.game.undo_action()
        self.assertTrue(cell.revealed)
        self.assertEqual(self.game.last_action, "Undo is only available in Practice mode")

        self.game.redo_action()
        self.assertEqual(self.game.last_action, "Redo is only available in Practice mode")

    def test_new_game_clears_history(self):
        # a reset should wipe both stacks
        cell = self.hidden_safe_cell()
        self.do_move(lambda: self.game.board.reveal_check(cell.x, cell.y))
        self.assertEqual(len(self.game.undo_stack), 1)

        self.game.new_game()
        self.assertEqual(self.game.undo_stack, [])
        self.assertEqual(self.game.redo_stack, [])

    def test_new_move_clears_redo_stack(self):
        cell = self.hidden_safe_cell()
        self.do_move(lambda: self.game.board.reveal_check(cell.x, cell.y))
        self.game.undo_action()
        self.assertEqual(len(self.game.redo_stack), 1)

        other = self.hidden_safe_cell()
        self.do_move(lambda: self.game.board.reveal_check(other.x, other.y))
        self.assertEqual(self.game.redo_stack, [])

    def test_undo_restores_elapsed_time(self):
        # pretend the game has been running 5 seconds before the move
        cell = self.hidden_safe_cell()
        self.game.start_ms -= 5000
        self.do_move(lambda: self.game.board.reveal_check(cell.x, cell.y))

        self.game.undo_action()
        elapsed = self.game.elapsed_ms()
        self.assertGreaterEqual(elapsed, 4900)
        self.assertLess(elapsed, 6000)

    def test_practice_results_are_not_tracked(self):
        # practice is recreational, so the app shouldnt receive a result
        mine = next(cell for row in self.game.board.board for cell in row if cell.mine)
        self.do_move(lambda: self.game.board.reveal_check(mine.x, mine.y))
        self.game.update()

        self.assertIsNotNone(self.game.result)
        self.assertIsNone(self.app.last_result)


if __name__ == "__main__":
    # direct run support, same as the other test files
    unittest.main()

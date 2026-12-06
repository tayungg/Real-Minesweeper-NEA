"""Tests for board generation and history snapshots."""
import unittest

from board import Board, BoardState


class FirstClickTests(unittest.TestCase):
    # verifies the first click is always safe and opens an area
    def test_first_click_opens_a_zero_cell_area(self):
        board = Board(9, 9, 10)
        # safe_area=True is what practice/no-guessing use
        board.generate_board(4, 4, safe_area=True)
        board.reveal_check(4, 4)

        # the clicked cell and all eight neighbours must be safe and revealed
        for nx, ny in [(4, 4), *board.neighbours(4, 4)]:
            cell = board.cell_at(nx, ny)
            self.assertFalse(cell.mine)
            self.assertTrue(cell.revealed)

        self.assertEqual(len(board.mines), 10)

    def test_dense_board_falls_back_to_clicked_cell_only(self):
        # 8 mines on a 3x3 cant clear all neighbours, so only the click is protected
        board = Board(3, 3, 8)
        board.generate_board(1, 1)
        board.reveal_check(1, 1)

        self.assertEqual(len(board.mines), 8)
        self.assertNotIn((1, 1), board.mines)

    def test_classic_only_protects_the_clicked_cell(self):
        # default (classic) behaviour: neighbours may still be mines
        board = Board(9, 9, 10)
        board.generate_board(4, 4)
        self.assertNotIn((4, 4), board.mines)
        self.assertEqual(len(board.mines), 10)


class SnapshotTests(unittest.TestCase):
    # undo/redo relies on snapshot() + restore() round-tripping exactly
    def make_board(self):
        board = Board(9, 9, 10)
        board.generate_board(4, 4)
        board.reveal_check(4, 4)
        return board

    def test_restore_undoes_reveals_and_flags(self):
        board = self.make_board()
        snapshot = board.snapshot()
        revealed_before = board.revealed_safe
        flags_before = board.flagged_count

        # mutate: reveal a hidden cell and flag another
        hidden = next(c for row in board.board for c in row
                      if not c.revealed and not c.mine)
        board.reveal_check(hidden.x, hidden.y)
        flag = next(c for row in board.board for c in row
                    if not c.revealed and not c.mine)
        board.toggle_flag(flag.x, flag.y)

        board.restore(snapshot)

        self.assertEqual(board.revealed_safe, revealed_before)
        self.assertEqual(board.flagged_count, flags_before)
        self.assertFalse(flag.flagged)
        self.assertEqual(board.state, BoardState.PLAYING)

    def test_restore_brings_back_lost_state(self):
        board = self.make_board()
        snapshot = board.snapshot()

        mine = next(c for row in board.board for c in row if c.mine)
        board.reveal_check(mine.x, mine.y)
        self.assertEqual(board.state, BoardState.LOST)

        board.restore(snapshot)
        self.assertEqual(board.state, BoardState.PLAYING)
        self.assertIsNone(board.exploded)


if __name__ == "__main__":
    # allows running this file directly, as well as via unittest discover
    unittest.main()

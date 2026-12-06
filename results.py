"""Immutable description of a finished game.

This is the boundary between the game and anything that consumes results
(statistics, database, post-game analysis). Keeping it separate means the
game screen never needs to know about storage.
"""
from dataclasses import dataclass
from typing import TYPE_CHECKING

from board import BoardState
from config import Difficulty, GameMode

if TYPE_CHECKING:
    from board import Board


@dataclass(frozen=True)
class GameResult:
    # frozen so a finished game's stats cant be edited after the fact
    mode: GameMode
    difficulty: Difficulty
    won: bool
    seconds: float
    revealed: int
    flags: int
    width: int
    height: int
    mine_count: int

    @property
    def efficiency(self) -> float:
        """Revealed safe cells per second.

        This is the simplest useful efficiency measure. It can later be
        replaced with 3BV/s without changing callers.
        """
        # max(..., 1.0) stops a divide by zero on instant/0s results
        return self.revealed / max(self.seconds, 1.0)


def build_result(board: "Board", mode: GameMode, difficulty: Difficulty,
                 seconds: float) -> GameResult:
    """Snapshot a finished board into a GameResult."""
    # copy everything out of the board now, the board may be reset later
    return GameResult(
        mode=GameMode(mode),
        difficulty=Difficulty(difficulty),
        won=board.state == BoardState.WON,
        seconds=seconds,
        revealed=board.revealed_safe,
        flags=board.flagged_count,
        width=board.width,
        height=board.height,
        mine_count=board.MineCount,
    )

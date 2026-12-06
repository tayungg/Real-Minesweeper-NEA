
# config.py
# central place for difficulties, modes and which generator each mode uses
from enum import Enum

from generators import classic, no_guessing, practice, puzzle


class Difficulty(str, Enum):
    # values double as the labels shown in the UI
    BEGINNER = "Beginner"
    INTERMEDIATE = "Intermediate"
    EXPERT = "Expert"
    CUSTOM = "Custom"


class GameMode(str, Enum):
    # classic = normal rules, no guessing = solvable boards,
    # practice = bigger safe start + undo/redo, puzzle = small solvable snippets
    CLASSIC = "Classic"
    NO_GUESSING = "No Guessing"
    PRACTICE = "Practice"
    PUZZLE = "Puzzle"


DIFFICULTIES = tuple(d.value for d in Difficulty)
GAME_MODES = tuple(m.value for m in GameMode)

# Practice mode is for learning and should not write competitive statistics.
TRACKED_GAME_MODES = (GameMode.CLASSIC, GameMode.NO_GUESSING)

PRESETS = {
    # name: (width, height, mines)
    Difficulty.BEGINNER:     (9, 9, 10),
    Difficulty.INTERMEDIATE: (16, 16, 40),
    Difficulty.EXPERT:       (30, 16, 99),
}

GAMEMODES = {
    # mode -> generator(width, height, mine_count, x, y)
    GameMode.CLASSIC:     classic.generate,
    GameMode.NO_GUESSING: no_guessing.generate,
    GameMode.PRACTICE:    practice.generate,
    GameMode.PUZZLE:      puzzle.generate,
}

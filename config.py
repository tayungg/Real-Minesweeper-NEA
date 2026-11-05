# config.py
from enum import StrEnum

from generators import classic, no_guessing


class Difficulty(StrEnum):
    BEGINNER = "Beginner"
    INTERMEDIATE = "Intermediate"
    EXPERT = "Expert"
    CUSTOM = "Custom"


class GameMode(StrEnum):
    CLASSIC = "Classic"
    NO_GUESSING = "No Guessing"
    PRACTICE = "Practice"


DIFFICULTIES = tuple(d.value for d in Difficulty)
GAME_MODES = tuple(m.value for m in GameMode)

# Practice mode is for learning and should not write competitive statistics.
TRACKED_GAME_MODES = (GameMode.CLASSIC, GameMode.NO_GUESSING)

PRESETS = {
    Difficulty.BEGINNER:     (9, 9, 10),
    Difficulty.INTERMEDIATE: (16, 16, 40),
    Difficulty.EXPERT:       (30, 16, 99),
}

GAMEMODES = {
    GameMode.CLASSIC:     classic.generate,
    GameMode.NO_GUESSING: no_guessing.generate,
    # Practice uses normal random boards; it only adds undo/redo and hints.
    GameMode.PRACTICE:    classic.generate,
}

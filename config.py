# config.py
from generators import classic, no_guessing

PRESETS = {
    "Beginner":     (9, 9, 10),
    "Intermediate": (16, 16, 40),
    "Expert":       (30, 16, 99),
    "Custom":	    (100, 100, 500)}


GAMEMODES = {
    "Classic":      classic.generate,
    "No Guessing":  no_guessing.generate,
}
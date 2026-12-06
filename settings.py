"""User settings: schema, validation and (for now) JSON persistence.

To add a new setting later, add one Setting(...) line to SCHEMA. The settings
screen builds its rows from this list, so no other UI code needs changing.
When the database is added, only load() and save() need to change.
"""
import json
from dataclasses import dataclass
from pathlib import Path

SETTINGS_FILE = Path(__file__).resolve().parent / "settings.json"


@dataclass(frozen=True)
class Setting:
    # one row on the settings page; kind decides which control it gets
    key: str
    label: str
    kind: str            # "toggle" or "stepper"
    default: object
    minimum: int = 0
    maximum: int = 0
    step: int = 1
    section: str = ""


SCHEMA = [
    # add new settings here and the settings screen picks them up automatically
    Setting("fullscreen", "Fullscreen", "toggle", False, section="Display"),
    Setting("cell_size", "Cell size", "stepper", 30, 16, 64, 2, section="Display"),
    Setting("custom_width", "Width", "stepper", 20, 5, 100, 1, section="Custom board"),
    Setting("custom_height", "Height", "stepper", 20, 5, 100, 1, section="Custom board"),
    Setting("custom_mines", "Mines", "stepper", 60, 1, 9999, 1, section="Custom board"),
]

_BY_KEY = {s.key: s for s in SCHEMA}


class Settings:
    def __init__(self):
        # start from defaults, load() overwrites with anything saved
        self.values = {s.key: s.default for s in SCHEMA}

    def __getitem__(self, key):
        return self.values[key]

    def set(self, key, value):
        # clamp steppers to their range and bool-coerce toggles
        s = _BY_KEY[key]
        if s.kind == "toggle":
            value = bool(value)
        else:
            value = max(s.minimum, min(s.maximum, int(value)))
        self.values[key] = value
        self._normalise()

    def _normalise(self):
        # a board needs at least one safe cell for the first click
        cells = self.values["custom_width"] * self.values["custom_height"]
        self.values["custom_mines"] = min(self.values["custom_mines"], cells - 1)

    def custom_board(self):
        # packs the three custom values into the tuple generators expect
        v = self.values
        return (v["custom_width"], v["custom_height"], v["custom_mines"])

    def load(self):
        # json persistence for now, swapped for the database later
        try:
            data = json.loads(SETTINGS_FILE.read_text())
        except (OSError, ValueError):
            return  # missing or corrupt file: keep defaults
        if not isinstance(data, dict):
            return
        for key in _BY_KEY:
            if key in data:
                try:
                    self.set(key, data[key])
                except (TypeError, ValueError):
                    pass  # bad value in the file, just ignore it

    def save(self):
        # write the whole values dict, indent makes it human-editable
        try:
            SETTINGS_FILE.write_text(json.dumps(self.values, indent=2))
        except OSError:
            pass

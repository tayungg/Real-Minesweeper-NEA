import sys, os

# use system pygame if available, otherwise fall back to the bundled libs folder
try:
    import pygame
except ImportError:
    sys.path.insert(0, os.path.join(os.path.dirname(__file__), "libs 3.1.1"))
    import pygame

from app import App


if __name__ == "__main__":
    # just build the app and hand over to its main loop
    App().run()

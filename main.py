import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "libs 3.1.1"))

import pygame
from app import App


if __name__ == "__main__":
    App().run()

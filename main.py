# import sys, os
# sys.path.insert(0, os.path.join(os.path.dirname(__file__), "libs"))

import pygame
print(pygame.__file__)

from app import App

if __name__ == "__main__":
    App().run()
 

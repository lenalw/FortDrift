"""Starts the game: initializes pygame and runs the game loop"""

import pygame
from controller.game_controller import GameController


def main() -> None:
    """Starts pygame, then runs the game until the window is closed"""
    pygame.init()
    pygame.display.set_caption("Fortdrift")

    controller = GameController()
    controller.run()

    pygame.quit()


if __name__ == "__main__":
    main()

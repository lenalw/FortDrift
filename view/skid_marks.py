# TIRE MARKS (test feature, can be removed later) 
# ~~ Sabby:
# 
# Just playing around: a more visual way to see the car physics and when the
# drift is activated. While car.is_drifting is True, the two rear wheels leave
# short dark marks that fade out after a moment.
#
# Left in so the others can see it.
# To remove it: delete this file and the 4 lines marked "skid marks" in
# view/game_view.py.

import math
import pygame
from constants import WINDOW_WIDTH, WINDOW_HEIGHT, CAR_WIDTH, CAR_HEIGHT

SKID_COLOR = (25, 25, 25)
SKID_ALPHA = 120        # opacity of a fresh mark (0 = invisible, 255 = solid)
SKID_WIDTH = 4
SKID_LIFETIME = 45      # frames a mark stays visible (0.75 s at 60 FPS)
MAX_MARK_JUMP = 30      # a longer line means the car was teleported (respawn), so don't draw it


class SkidMarks:
    """Short fading tire marks behind drifting cars."""

    def __init__(self) -> None:
        self.layer = pygame.Surface((WINDOW_WIDTH, WINDOW_HEIGHT), pygame.SRCALPHA)
        self.segments = []      # each segment is [start, end, age in frames]
        self.last_wheels = {}   # car -> its rear wheel positions last frame (only while drifting)

    def clear(self) -> None:
        """Removes every mark, called when a new race starts."""
        self.segments = []
        self.last_wheels = {}

    def update(self, cars) -> None:
        """Ages the old marks, removes the expired ones, then adds one segment per drifting car."""
        for segment in self.segments:
            segment[2] += 1
        self.segments = [segment for segment in self.segments if segment[2] < SKID_LIFETIME]

        for car in cars:
            if not car.is_drifting:
                self.last_wheels.pop(car, None)   # the next drift starts a new trail
                continue
            wheels = self.get_rear_wheels(car)
            previous = self.last_wheels.get(car)
            if previous is not None and math.dist(previous[0], wheels[0]) < MAX_MARK_JUMP:
                for start, end in zip(previous, wheels):
                    self.segments.append([start, end, 0])
            self.last_wheels[car] = wheels

    def draw(self, screen: pygame.Surface) -> None:
        """Draws every mark, more transparent the older it is."""
        self.layer.fill((0, 0, 0, 0))
        for start, end, age in self.segments:
            alpha = int(SKID_ALPHA * (1 - age / SKID_LIFETIME))
            pygame.draw.line(self.layer, (*SKID_COLOR, alpha), start, end, SKID_WIDTH)
        screen.blit(self.layer, (0, 0))

    @staticmethod
    def get_rear_wheels(car) -> list[tuple[float, float]]:
        """Positions of the two rear wheels: behind the center, then to the left and to the right."""
        fx, fy = car.get_forward_vector()
        lx, ly = fy, -fx                      # left vector, same as in Car
        rear_x = car.x - fx * CAR_HEIGHT * 0.35
        rear_y = car.y - fy * CAR_HEIGHT * 0.35
        side = CAR_WIDTH * 0.35
        return [(rear_x + lx * side, rear_y + ly * side),
                (rear_x - lx * side, rear_y - ly * side)]

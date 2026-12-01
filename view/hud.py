import math
import pygame
from constants import (
    FONT_PATH, HINT_FONT_SIZE, WINDOW_WIDTH,
    COLOR_PANEL, COLOR_PANEL_BORDER, COLOR_TEXT, COLOR_ACCENT, COLOR_HINT
)
from model.car import Car

HUD_WIDTH = 200
HUD_HEIGHT = 90
HUD_MARGIN = 10
SPEED_TO_KMH = 40        # display scale: pixels per frame -> "km/h" shown to the player
# DRIFT_BAR_MAX = 1.5      # testing new function, might not be needed
COMPASS_RADIUS = 28
COLOR_DRIFT = (255, 60, 170)


class Hud:
    """Draws one panel per player with its speed, direction and drift. Only reads the cars."""

    def __init__(self) -> None:
        self.font = pygame.font.Font(FONT_PATH, HINT_FONT_SIZE)

    def draw(self, screen: pygame.Surface, cars: list[Car], player_names: list[str]) -> None:
        """Player 1's panel goes top left, player 2's top right."""
        for i, car in enumerate(cars):
            x = HUD_MARGIN if i == 0 else WINDOW_WIDTH - HUD_WIDTH - HUD_MARGIN
            self._draw_panel(screen, car, player_names[i], x, HUD_MARGIN)

    def _draw_panel(self, screen: pygame.Surface, car: Car, name: str, x: int, y: int) -> None:
        # see-through background so the track stays a bit visible under it
        background = pygame.Surface((HUD_WIDTH, HUD_HEIGHT), pygame.SRCALPHA)
        background.fill((*COLOR_PANEL, 200))
        screen.blit(background, (x, y))
        pygame.draw.rect(screen, COLOR_PANEL_BORDER, (x, y, HUD_WIDTH, HUD_HEIGHT), 2)

        speed = car.get_forward_speed()
        speed_text = f"{round(abs(speed) * SPEED_TO_KMH)} km/h"
        if speed < 0:
            speed_text += "  R"   # reversing
        screen.blit(self.font.render(name, False, COLOR_HINT), (x + 10, y + 6))
        screen.blit(self.font.render(speed_text, False, COLOR_TEXT), (x + 10, y + 30))

        self._draw_compass(screen, car, x + HUD_WIDTH - COMPASS_RADIUS - 10, y + HUD_HEIGHT // 2)
        self._draw_drift_bar(screen, car, x + 10, y + HUD_HEIGHT - 22)

    def _draw_compass(self, screen: pygame.Surface, car: Car, cx: int, cy: int) -> None:
        """Grey line: where the car points. Cyan line: where it is actually going."""
        pygame.draw.circle(screen, COLOR_HINT, (cx, cy), COMPASS_RADIUS, 1)

        # heading, from the angle (minus because screen y points down)
        rad = math.radians(car.angle)
        heading_end = (cx + COMPASS_RADIUS * math.cos(rad), cy - COMPASS_RADIUS * math.sin(rad))
        pygame.draw.line(screen, COLOR_HINT, (cx, cy), heading_end, 2)

        # velocity direction, only if the car is moving
        total_speed = math.hypot(car.vx, car.vy)
        if total_speed > 0.05:
            tip = (cx + COMPASS_RADIUS * car.vx / total_speed,
                   cy + COMPASS_RADIUS * car.vy / total_speed)
            pygame.draw.line(screen, COLOR_ACCENT, (cx, cy), tip, 3)
            pygame.draw.circle(screen, COLOR_ACCENT, tip, 4)   # arrow tip

    def _draw_drift_bar(self, screen: pygame.Surface, car: Car, x: int, y: int) -> None:
        """Bar filled by the sideways speed, pink with "DRIFT" while the tires slide."""
        bar_width, bar_height = 100, 10
        fill = min(car.slip, 1.0)
        color = COLOR_DRIFT if car.is_drifting else COLOR_HINT

        pygame.draw.rect(screen, COLOR_HINT, (x, y, bar_width, bar_height), 1)
        pygame.draw.rect(screen, color, (x, y, int(bar_width * fill), bar_height))
        if car.is_drifting:
            screen.blit(self.font.render("DRIFT", False, COLOR_DRIFT), (x + bar_width + 8, y - 8))

        
"""HUD band above the circuit: one panel per player and the race timer"""

import math
import pygame
from constants import (
    FONT_PATH, FONT_SIZE, HINT_FONT_SIZE, WINDOW_WIDTH, HUD_HEIGHT, CAR_MAX_SPEED, FPS, TIMER_WIDTH,
    COLOR_BG, COLOR_PANEL, COLOR_PANEL_BORDER, COLOR_TEXT, COLOR_ACCENT, COLOR_HINT,
    HUD_MARGIN, ICON_HEIGHT, SPEED_TO_KMH, SPEED_BAR_WIDTH, COMPASS_RADIUS, COLOR_DRIFT,
    FLASH_MS, SMALL_ICON_SIZE, ICON_GAP, HUD_FLAG_SIZE, HEART_GAP, CHECKPOINT_AREA, FLAG_WAVE_MS, MAX_HEALTH, NB_HEARTS, HEART_SIZE,
    ITEM_ICON_SIZE, HUD_LABEL_WIDTH
)
from model.car import Car
from model.race import Race
from view.asset_manager import AssetManager


def format_time(frames: int) -> str:
    """Returns a number of frames as a time (mm:ss.d)"""
    #the model counts frames and there are FPS frames in one second
    seconds = frames / FPS
    minutes = int(seconds // 60)
    seconds = seconds % 60

    return f"{minutes:02}:{seconds:04.1f}"


class Hud:
    """Draws the band above the circuit during the race, with one panel per player"""

    def __init__(self, assets: AssetManager) -> None:
        """Creates the fonts and loads the small images of the HUD once"""
        self.font = pygame.font.Font(FONT_PATH, FONT_SIZE)
        self.small_font = pygame.font.Font(FONT_PATH, HINT_FONT_SIZE)
        self.assets = assets

        # car design -> small car image already scaled, same idea as the menu images
        self.icons = dict()

        #each flag has 2 images (_1 and _2), shown one after the other the flag waves
        self.green_flags = []
        self.grey_flags = []
        for i in (1, 2):
            self.green_flags.append(self._load_small_icon(f"items/flag_green_{i}", HUD_FLAG_SIZE))
            self.grey_flags.append(self._load_small_icon(f"items/flag_gray_{i}", HUD_FLAG_SIZE))
        self.lap_icon = self._load_small_icon("items/checkered")

        # full heart, and a dark copy of it for the HP already lost
        self.heart = self._load_small_icon("items/heart", HEART_SIZE)
        self.empty_heart = None
        if self.heart is not None:
            self.empty_heart = self.heart.copy()
            # multiplying the colors by 70/255 darkens the heart but keeps its transparent background
            self.empty_heart.fill((70, 70, 70), special_flags=pygame.BLEND_RGB_MULT)
    
        # image of each item, shown in the panel of the player who holds it
        self.item_icons = dict()
        for name in ("mushroom", "banana", "bomb", "star", "rocket"):
            self.item_icons[name] = self._load_small_icon(f"items/{name}", ITEM_ICON_SIZE)
    
    def draw(self, screen: pygame.Surface, cars: list[Car], player_names: list[str], race: Race, race_frames: int) -> None:
        """Draws the band: player 1 on the left, the race time in the middle, player 2 on the right (like on the keyboard)"""
        pygame.draw.rect(screen, COLOR_BG, (0, 0, WINDOW_WIDTH, HUD_HEIGHT))

        # the 2 panels share what is left of the band once the timer has its place in the middle
        panel_width = (WINDOW_WIDTH - TIMER_WIDTH) // 2 - 2 * HUD_MARGIN
        panel_height = HUD_HEIGHT - 2 * HUD_MARGIN
        for i, car in enumerate(cars):
            panel = pygame.Rect(0, 0, panel_width, panel_height)
            if i == 0:
                panel.topleft = (HUD_MARGIN, HUD_MARGIN)
            else:
                panel.topright = (WINDOW_WIDTH - HUD_MARGIN, HUD_MARGIN)
            self._draw_panel(screen, panel, car, player_names[i], race, i)

        self._draw_timer(screen, race_frames)

    def _draw_timer(self, screen: pygame.Surface, race_frames: int) -> None:
        """Draws the time since the start of the race in the middle of the band, ex: 01:23.4"""
        timer_box = pygame.Rect(0, 0, TIMER_WIDTH - 2 * HUD_MARGIN, HUD_HEIGHT - 2 * HUD_MARGIN)
        timer_box.center = (WINDOW_WIDTH // 2, HUD_HEIGHT // 2)
        pygame.draw.rect(screen, COLOR_PANEL, timer_box, border_radius=8)
        pygame.draw.rect(screen, COLOR_PANEL_BORDER, timer_box, 2, border_radius=8)

        time_text = format_time(race_frames)

        label_surf = self.small_font.render("Time", False, COLOR_HINT)
        screen.blit(label_surf, label_surf.get_rect(center=(timer_box.centerx, timer_box.y + 18)))
        time_surf = self.font.render(time_text, False, COLOR_ACCENT)
        screen.blit(time_surf, time_surf.get_rect(center=(timer_box.centerx, timer_box.y + 46)))

    def _draw_panel(self, screen: pygame.Surface, panel: pygame.Rect, car: Car, name: str, race: Race, player: int) -> None:
        """Draws the panel of one player, in columns:
        car | name, lap, hearts | speed, grip, checkpoints | km/h and compass | item, traps"""
        pygame.draw.rect(screen, COLOR_PANEL, panel, border_radius=8)
        pygame.draw.rect(screen, COLOR_PANEL_BORDER, panel, 2, border_radius=8)

        # y of the 3 lines of the panel
        line_1 = panel.y + 4
        line_2 = panel.y + 33
        line_3 = panel.y + 57

        car_icon = self._get_icon(car.design)
        if car_icon is not None:
            screen.blit(car_icon, car_icon.get_rect(center=(panel.x + 25, panel.centery)))

        # name, lap and hearts: who the player is and where they are in the race
        name_x = panel.x + 48
        name_surf = self.font.render(name, False, COLOR_TEXT)
        screen.blit(name_surf, (name_x, line_1 - 4))
        self._draw_lap(screen, race, player, name_x, line_2)
        self._draw_hearts(screen, car, name_x, line_3 + 1)

        # speed and grip bars, labelled the same way, and the checkpoint flags on the line of the hearts
        bars_x = panel.x + 190
        self._draw_speed_bar(screen, car, bars_x, line_1 + 9)
        self._draw_drift_bar(screen, car, bars_x, line_2 + 5)
        self._draw_checkpoints(screen, race, player, bars_x, line_3 + 1)

        # speed in km/h right above the compass
        compass_x = panel.x + 337
        self._draw_speed_text(screen, car, compass_x, line_1)
        self._draw_compass(screen, car, compass_x, panel.y + 50)

        # item and traps: their own column, on the right of the panel
        item_x = panel.right - 68
        self._draw_item(screen, race, player, item_x, line_1 - 2)
        traps = self.small_font.render(f"TRAPS {race.traps_left[player]}", False, COLOR_HINT)
        screen.blit(traps, (item_x, line_3 + 3))

    def _draw_speed_text(self, screen: pygame.Surface, car: Car, center_x: int, y: int) -> None:
        """Draws the speed in km/h, centered on center_x, with R when the car reverses"""
        speed = car.get_forward_speed()
        speed_text = f"{round(abs(speed) * SPEED_TO_KMH)} km/h"
        if speed < 0:
            speed_text += " R" #reversing
        speed_surf = self.small_font.render(speed_text, False, COLOR_ACCENT)   # same cyan as the speed bar
        screen.blit(speed_surf, speed_surf.get_rect(midtop=(center_x, y)))

    def _draw_speed_bar(self, screen: pygame.Surface, car: Car, x: int, y: int) -> None:
        """Draws the label SPEED and a bar after it, full at CAR_MAX_SPEED (same look as the grip bar)"""
        # min because a boost can go faster than CAR_MAX_SPEED, the bar must not overflow
        fill = min(abs(car.get_forward_speed()) / CAR_MAX_SPEED, 1.0)
        self._draw_bar(screen, "SPEED", COLOR_HINT, COLOR_ACCENT, fill, x, y)

    def _draw_bar(self, screen: pygame.Surface, label: str, label_color: tuple, color: tuple, fill: float,
                  x: int, y: int, filled: bool = True) -> None:
        """Draws a label and, after it, a bar filled from 0.0 (empty) to 1.0 (full).
        filled=False draws only the outline (used to make the DRIFT bar flash)"""
        label_surf = self.small_font.render(label, False, label_color)
        screen.blit(label_surf, label_surf.get_rect(midleft=(x, y + 5)))
        bar_x = x + HUD_LABEL_WIDTH
        #last param = border width so only the outline is drawn
        pygame.draw.rect(screen, COLOR_HINT, (bar_x, y, SPEED_BAR_WIDTH, 10), 1)
        if filled:
            pygame.draw.rect(screen, color, (bar_x, y, int(SPEED_BAR_WIDTH * fill), 10))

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
        """Grip left before the tires slide: full when driving straight, shrinks in corners.
        While drifting the bar is full and flashes pink, with the label DRIFT."""
        if car.is_drifting:
            label, color = "DRIFT", COLOR_DRIFT
            fill = 1.0
            flash_on = (pygame.time.get_ticks() // FLASH_MS) % 2 == 0   # on/off every FLASH_MS
        else:
            label, color = "GRIP", COLOR_HINT
            fill = 1.0 - min(car.slip, 1.0)   # grip left
            flash_on = True

        self._draw_bar(screen, label, color, color, fill, x, y, flash_on)

    def _draw_lap(self, screen: pygame.Surface, race: Race, player: int, x: int, y: int) -> None:
        """Draws the lap the player is driving, ex: "Lap 2/3", with a small checkered icon before it"""
        #race.laps counts the laps already finished, so +1 for the current one
        lap = min(race.laps[player] + 1, race.total_laps)

        if self.lap_icon is not None:
            screen.blit(self.lap_icon, (x, y + 2))
            x += SMALL_ICON_SIZE + ICON_GAP #the text goes after the icon

        lap_surf = self.small_font.render(f"Lap {lap}/{race.total_laps}", False, COLOR_ACCENT)
        screen.blit(lap_surf, (x, y))

    def _draw_checkpoints(self, screen: pygame.Surface, race: Race, player: int, x: int, y: int) -> None:
        """Draws one flag per checkpoint: green and waving if it is crossed, grey if not.
        If the flags don't fit or an image is missing, shows a text like "CP 1/3" instead"""
        nb_passed = len(race.checkpoints_passed[player])
        nb_checkpoints = race.nb_checkpoints

        step = HUD_FLAG_SIZE + ICON_GAP
        # n flags have only n - 1 gaps between them
        row_width = nb_checkpoints * step - ICON_GAP

        if row_width > CHECKPOINT_AREA or None in self.green_flags or None in self.grey_flags:
            # cyan when every checkpoint is crossed, so the player knows the finish line will count
            if nb_passed >= nb_checkpoints:
                color = COLOR_ACCENT
            else:
                color = COLOR_TEXT
            cp_surf = self.small_font.render(f"CP {nb_passed}/{nb_checkpoints}", False, color)
            screen.blit(cp_surf, (x, y))
            return

        #0 or 1 : which image of the flag, changes every FLAG_WAVE_MS
        frame = (pygame.time.get_ticks() // FLAG_WAVE_MS) % 2
        for k in range(nb_checkpoints):
            # only the number of crossed checkpoints matters, not which ones
            if k < nb_passed:
                flag = self.green_flags[frame]
            else:
                flag = self.grey_flags[0] #not crossed yet: the grey flag doesn't move
            screen.blit(flag, (x + k * step, y + 2))
   
   
    def _draw_hearts(self, screen: pygame.Surface, car: Car, x: int, y: int) -> None:
        """Draws the HP of the car as NB_HEARTS hearts: full, partly full or empty (dark)"""
        if self.heart is None:
            return
        hp_per_heart = MAX_HEALTH / NB_HEARTS
        for k in range(NB_HEARTS):
            heart_x = x + k * (HEART_SIZE + HEART_GAP)
            screen.blit(self.empty_heart, (heart_x, y))
            # how full this heart is: 1 = full, 0.5 = half, 0 = empty
            fill = min(max((car.health - k * hp_per_heart) / hp_per_heart, 0.0), 1.0)
            if fill > 0:
                # only the left part of the full heart is drawn over the empty one
                screen.blit(self.heart, (heart_x, y), area=(0, 0, round(HEART_SIZE * fill), HEART_SIZE))
   
    def _draw_item(self, screen: pygame.Surface, race: Race, player: int, x: int, y: int) -> None:
        """Draws the label ITEM and under it a box with the image of the item held by the player (empty if no item)"""
        label = self.small_font.render("ITEM", False, COLOR_HINT)
        screen.blit(label, (x, y))
        box = pygame.Rect(x, y + label.get_height(), ITEM_ICON_SIZE + 4, ITEM_ICON_SIZE + 4)
        pygame.draw.rect(screen, COLOR_HINT, box, 1, border_radius=4)
        item = race.items[player]
        if item is not None:
            icon = self.item_icons.get(item.get_name())
            if icon is not None:
                screen.blit(icon, icon.get_rect(center=box.center))
   
    #helper functions
   
   
    def _load_small_icon(self, name: str, size: int = SMALL_ICON_SIZE) -> pygame.Surface | None:
        """Returns the image assets/<name>.png scaled to size x size, or None if there is no image"""
        image = self.assets.get(name)
        if image is None:
            return None
        # scale and not smoothscale: pixel art images, smoothscale would make them blurry
        return pygame.transform.scale(image, (size, size))

    def _get_icon(self, design: str) -> pygame.Surface | None:
        """Returns the image of the car design scaled to ICON_HEIGHT, or None if there is no
        assets/cars/<design>.png. The scaled image is kept in self.icons for the next frames"""
        if design not in self.icons:
            image = self.assets.get(f"cars/{design}")
            if image is not None:
                # same height for every car, the width keeps the image proportions
                scale = ICON_HEIGHT / image.get_height()
                image = pygame.transform.smoothscale_by(image, scale)
            # None is stored too, so we don't search a missing image again every frame
            self.icons[design] = image
        return self.icons[design]

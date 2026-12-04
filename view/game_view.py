import math
import pygame
from constants import (
    WINDOW_WIDTH, WINDOW_HEIGHT, TILE_SIZE, HUD_HEIGHT,
    COLOR_BG, COLOR_TEXT, COLOR_ACCENT, COLOR_PANEL, COLOR_PANEL_BORDER,
    COLOR_HINT, GameState, FONT_PATH, FONT_SIZE, HINT_FONT_SIZE, TERRAIN_TYPES,
    PREVIEW_WIDTH, PREVIEW_HEIGHT, HUD_MARGIN, TIMER_WIDTH, CAR_PREVIEW_HEIGHT, BIG_FONT_SIZE, FLAG_WAVE_MS,
    FINISH_FLAG_SIZE, MIN_LAPS, MAX_LAPS, FPS, GO_SECONDS, COUNTDOWN_FONT_SIZE, TRACK_OBJECT_SIZE, BOMB_RADIUS, ASSETS_DIR,
    SKID_MIN_FRAMES, SKID_FADE_MS, IMPACT_COOLDOWN
)
from model.car import Car
from model.game_model import GameModel
from view.asset_manager import AssetManager
from view.circuit_renderer import CircuitRenderer
from view.car_view import CarSprite
from view.forest_theme import ForestTheme
from view.city_theme import CityTheme
from view.desert_theme import DesertTheme
from view.theme import Theme
from view.hud import Hud, format_time
from view.skid_marks import SkidMarks

# keyboard maps of the controls page: same layout for both players, only the keys change
# (text on the key, action, column, row, width in keys)
# keep them in sync with PLAYER_1_KEYS / PLAYER_2_KEYS / TRAP_KEYS in controller/input_handler.py
def make_keyboard_map(gas: str, left: str, reverse: str, right: str, brake: str, respawn: str,
                      item: str, traps: tuple[str, str, str]) -> list[tuple]:
    """Places the keys of one player: driving keys on the left (gas, left / reverse / right, brake, respawn),
    trap keys and item key on the right"""
    banana, bomb, oil = traps
    return [
        (gas, "gas", 1, 0, 1),
        (left, "left", 0, 1, 1), (reverse, "reverse", 1, 1, 1), (right, "right", 2, 1, 1),
        (brake, "brake / drift", 0, 2, 1.5), (respawn, "respawn", 1.5, 2, 1.5),
        (banana, "banana", 4, 0, 1), (bomb, "bomb", 5, 0, 1), (oil, "oil", 6, 0, 1),
        (item, "use item", 4, 1, 3),
    ]

KEYBOARD_MAPS = [
    make_keyboard_map("Z/W", "Q/A", "S", "D", "L Shift", "L Ctrl", "Space", ("X", "C", "V")),   # player 1 (AZERTY and QWERTY)
    make_keyboard_map("UP", "LEFT", "DOWN", "RIGHT", "R Shift", "R Ctrl", "Enter", ("I", "O", "P")),   # player 2
]
# triangle of each arrow key, in units of 10 pixels from the center of the key
ARROW_POINTS = {
    "UP": [(0, -1), (-1, 1), (1, 1)],
    "DOWN": [(0, 1), (-1, -1), (1, -1)],
    "LEFT": [(-1, 0), (1, -1), (1, 1)],
    "RIGHT": [(1, 0), (-1, -1), (-1, 1)],
}
KEY_SIZE = 52
KEY_GAP = 8
KEY_ROW_HEIGHT = 82     # key + its caption under it
SMALL_FONT_SIZE = 18
RULES_PAGES = ["Controls", "How to play", "Terrains", "Blocks, items and traps"]   # pages shown before the race, in order
RULE_CARD_HEIGHT = 170
RULE_CARD_GAP = 12
RULE_ICON_SIZE = 56      # height of the pictures of the rules (one tile)
RULE_ICON_WIDTH = 260    # room for up to 4 tiles side by side
LEGEND_ICON_SIZE = 44    # pictures of the blocks, items and traps page
LEGEND_ROW_HEIGHT = 76

# terrains of the 3rd page: a picture that is only a terrain name is drawn as that terrain's tile
LEGEND_TERRAINS = [
    ("road", "Road", "full grip: the fastest ground, hard to drift"),
    ("grass", "Grass", "slows you down, the car slides easily"),
    ("dirt", "Dirt", "accelerates and brakes less, a slide lasts long"),
    ("ice", "Ice", "almost no grip: you slide all the time"),
    ("void", "Void", "you fall and go back to your last checkpoint"),
    ("water", "Water", "like the void, but you also lose a heart"),
    ("wall", "Wall", "you bounce off, a hard hit costs hearts"),
    ("tree", "Tree", "same as a wall"),
]

# blocks, items and traps of the 4th page: (picture, name, what it does)
# a picture is "blocks/<name>" (drawn on a road tile) or "items/<name>" (image alone)
LEGEND_BLOCKS = [
    ("blocks/boost", "Boost", "big burst of speed"),
    ("blocks/oil", "Oil", "pushes you sideways: you drift"),
    ("blocks/barrel", "Barrel", "hurts and slows you down a lot"),
    ("blocks/steering_lock", "Steering lock", "no turning until the next checkpoint"),
    ("blocks/brake_lock", "Brake lock", "no brake or reverse until the next checkpoint"),
    ("blocks/engine_off", "Engine off", "no gas until the next checkpoint"),
    ("blocks/reset", "Reset", "cancels every lock"),
    ("blocks/repair", "Repair", "gives all your hearts back"),
    ("blocks/item", "? block", "gives you a random item"),
]
LEGEND_ITEMS = [
    ("items/mushroom", "Mushroom", "a burst of speed"),
    ("items/banana", "Banana", "drops a peel behind you"),
    ("items/bomb", "Bomb", "drops a bomb that explodes 2 seconds later"),
    ("items/star", "Star", "invincible for 10 seconds"),
    ("items/rocket", "Rocket", "a bomb lands right on your opponent"),
]
LEGEND_TRAPS = [
    ("items/banana", "Banana peel", "a car on it loses most of its speed"),
    ("items/bomb", "Bomb", "explodes 2 seconds later, stops and hurts the cars around"),
    ("blocks/oil", "Oil slick", "a car on it slides and drifts"),
]

# sections of each legend page: (title, entries)
TERRAIN_SECTIONS = [("The ground under your car", LEGEND_TERRAINS)]
LEGEND_SECTIONS = [
    ("Blocks on the track", LEGEND_BLOCKS),
    ("Items: drive on a ? block, use it with Space / Enter", LEGEND_ITEMS),
    ("Traps: 3 per race, drop them with X C V / I O P", LEGEND_TRAPS),
]

class GameView:
    """Draws the current screen of the game (menus or race) by reading the model"""

    def __init__(self, screen: pygame.Surface) -> None:
        """Creates the fonts, loads every image once and prepares the themes and the menu states"""
        self.screen = screen
        self.font = pygame.font.Font(FONT_PATH, FONT_SIZE)
        self.hint_font = pygame.font.Font(FONT_PATH, HINT_FONT_SIZE)
        self.big_font = pygame.font.Font(FONT_PATH, BIG_FONT_SIZE)
        self.countdown_font = pygame.font.Font(FONT_PATH, COUNTDOWN_FONT_SIZE)

        # countdown sounds: one file with the whole countdown if there is one,
        # otherwise a beep for 3, 2, 1 and a higher one for GO!
        self.countdown_track = self._load_sound("countdown.wav")
        self.beep_sound = self._load_sound("countdown_beep.wav")
        self.go_sound = self._load_sound("countdown_go.wav")
        self.last_countdown_number = None  # number that already beeped, so each number beeps once

        # race sounds: a skid loop while a car drifts, a hit when a car loses HP
        self.skid_sound = self._load_sound("skid.ogg")
        self.impact_sound = self._load_sound("impact.ogg")
        self.skid_playing = False
        #one value per player, filled in set_cars
        self.drift_frames = [] #frames the car has been drifting
        self.last_health = [] #HP of the car at the previous frame
        self.impact_wait = [] #frames left before the car can play the impact sound again
        # True when the players turned the sounds off with F2
        self.muted = False

        self.small_font = pygame.font.Font(FONT_PATH, SMALL_FONT_SIZE)
        self.assets = AssetManager()
        self.circuit_renderer = CircuitRenderer(self.assets)

        self.themes = [None, ForestTheme(self.assets), CityTheme(self.assets), DesertTheme(self.assets)]
        self.theme_index = 0 #None default, will be chosen by the user

        #rows of the car menu, from top to bottom: (player index, what the row changes)
        self.car_rows = [(0, "name"), (0, "type"), (0, "color"), (1, "name"), (1, "type"), (1, "color")]
        # index in car_rows of the current step, moved with Enter (next) and Esc (back)
        self.car_focus = 0
        # page of the rules shown before the race (index in RULES_PAGES)
        self.rules_page = 0
        # screen the rules go back to when they close, if they were opened with F1
        # (None: the rules shown before the first race, they lead to the 3, 2, 1)
        self.rules_back_to = None

        # selected button of the "quit the race?" window, No by default so a quick Enter does not quit
        self.quit_yes = False
        #see-through darker layer drawn over the frozen race behind the quit window
        self.dark_overlay = pygame.Surface((WINDOW_WIDTH, WINDOW_HEIGHT), pygame.SRCALPHA)
        self.dark_overlay.fill((0, 0, 0, 160))

        self.cars = []

        # "<theme folder>/<circuit name>" -> preview image already scaled, so we scale each image only once
        self.previews = dict()
        # car design -> car image already scaled for the car menu, same idea as self.previews
        self.car_images = dict()
        self.hud = Hud(self.assets) #band above the circuit with the stats of each player
        # the race is drawn here first, then this surface is pasted under the HUD band so the circuit, the cars and the skid marks keep their model coordinates
        self.track_surface = pygame.Surface((WINDOW_WIDTH, WINDOW_HEIGHT - HUD_HEIGHT))
        # images of the bananas and bombs lying on the track, and of the explosion
        self.item_images = dict()
        for name in ("banana", "bomb"):
            image = self.assets.get(f"items/{name}")
            if image is not None:
                self.item_images[name] = pygame.transform.scale(image, (TRACK_OBJECT_SIZE, TRACK_OBJECT_SIZE))
        oil = self.assets.get("blocks/oil")
        if oil is not None:
            self.item_images["oil"] = pygame.transform.scale(oil, (TRACK_OBJECT_SIZE, TRACK_OBJECT_SIZE))
        self.explosion_image = self.assets.get("items/fire")
        if self.explosion_image is not None:
            self.explosion_image = pygame.transform.scale(self.explosion_image, (2 * BOMB_RADIUS, 2 * BOMB_RADIUS))

        self.skid_marks = SkidMarks()   # skid marks: fading tire marks while drifting

        #end screen: 2 images of the green flag, shown one after the other so it waves
        self.finish_flags = []
        for i in (1, 2):
            flag = self.assets.get(f"items/flag_green_{i}")
            if flag is not None:
                # scale and not smoothscale: pixel art image, smoothscale would make it blurry
                flag = pygame.transform.scale(flag, (FINISH_FLAG_SIZE, FINISH_FLAG_SIZE))
                self.finish_flags.append(flag)

    def set_theme(self, theme: Theme | None) -> None:
        """Sets the Theme chosen by the user (None uses the terrain colors)"""
        self.circuit_renderer.theme = theme

    def draw(self, model: GameModel) -> None:
        """Draws the screen that matches model.state (the controller then shows it in the window)"""
        # ~~ Sabby : pygame.display.flip() moved from the end of this method to GameController.render (window fit fix)
        self.screen.fill(COLOR_BG)
        #the race is frozen or over: the cars still drift in the model, but the skid sound must stop
        if model.state != GameState.RACING:
            self._stop_skid()
        if model.state == GameState.MENU:
            self._draw_menu(model)

        elif model.state == GameState.THEME :
            self._draw_theme_choice(model)

        elif model.state == GameState.CIRCUIT :
            self._draw_circuit_choice(model)

        elif model.state == GameState.CAR :
            self._draw_car_choice(model)

        elif model.state == GameState.RACING:
            self._draw_racing(model)
            self._update_race_sounds(model)
            if model.race_frames < GO_SECONDS * FPS:
                self._draw_big_center_text("GO!", COLOR_PANEL_BORDER)
                if self.last_countdown_number is not None:
                    # first frame after the countdown: GO! sound, only once (already in the whole track)
                    if self.countdown_track is None:
                        self._play(self.go_sound)
                    self.last_countdown_number = None

        elif model.state == GameState.PAUSED:
            # the frozen race stays visible behind the window
            self._draw_racing(model)
            self._draw_quit_confirm()

        elif model.state == GameState.RULES:
            # opened before or during the race: the circuit and the cars stay visible behind the rules
            if self.rules_back_to in (None, GameState.RACING, GameState.PAUSED, GameState.COUNTDOWN):
                self._draw_racing(model)
            self._draw_rules(model)

        elif model.state == GameState.COUNTDOWN:
            self._draw_racing(model)
            number = model.get_countdown_number()
            self._draw_big_center_text(str(number), COLOR_ACCENT)
            if number != self.last_countdown_number:
                if self.countdown_track is not None:
                    # the whole countdown is one track: play it once, when the first number appears
                    if self.last_countdown_number is None:
                        self._play(self.countdown_track)
                else:
                    self._play(self.beep_sound)  # a new number appears: one beep
                self.last_countdown_number = number

        elif model.state == GameState.FINISHED:
            # same idea as the pause: the end of the race stays visible behind the results
            self._draw_racing(model)
            self._draw_finished(model)

        # F1 (rules) and F2 (sound) buttons on every screen but the title screen
        if model.state != GameState.MENU:
            self._draw_info_badge()
            self._draw_sound_badge()

    def _draw_menu(self, model: GameModel) -> None:
        """Draws the title screen: the FORTDRIFT logo, a car drifting across the screen
        and the Play / Quit buttons"""
        cx = WINDOW_WIDTH // 2
        time = pygame.time.get_ticks()

        # logo: dark outline, pink shadow, then the cyan letters, gently floating up and down
        logo_y = 200 + int(6 * math.sin(time / 400))
        self._draw_outlined_text(self.countdown_font, "FORTDRIFT", COLOR_PANEL_BORDER, (cx + 6, logo_y + 6))
        self._draw_outlined_text(self.countdown_font, "FORTDRIFT", COLOR_ACCENT, (cx, logo_y))

        self._draw_menu_car(model, time)

        options = ["PLAY (Enter)", "QUIT (Escape)"]
        for i, label in enumerate(options):
            y = 440 + i * 80
            rect = pygame.Rect(cx - 140, y - 25, 280, 50)
            pygame.draw.rect(self.screen, COLOR_PANEL, rect, border_radius=8)
            pygame.draw.rect(self.screen, COLOR_PANEL_BORDER,
                             rect, 2, border_radius=8)
            text_surf = self.font.render(
                label, False, COLOR_ACCENT if i == 0 else COLOR_TEXT)
            self.screen.blit(text_surf, text_surf.get_rect(center=rect.center))

    def _draw_outlined_text(self, font: pygame.font.Font, text: str, color: tuple[int, int, int],
                            center: tuple[int, int]) -> None:
        """Draws a text with a dark outline around it, so it stays readable on any background"""
        outline = font.render(text, False, COLOR_BG)
        for dx, dy in [(-4, 0), (4, 0), (0, -4), (0, 4)]:
            self.screen.blit(outline, outline.get_rect(center=(center[0] + dx, center[1] + dy)))
        surf = font.render(text, False, color)
        self.screen.blit(surf, surf.get_rect(center=center))

    def _draw_menu_car(self, model: GameModel, time: int) -> None:
        """A car crossing the bottom of the title screen in a loop, leaving pink drift lines behind it"""
        colors = model.car_catalogue.get("supercar", [])
        color = "red" if "red" in colors else (colors[0] if colors else None)   # red stands out on the dark background
        image = self._get_car_image(f"supercar/{color}") if color else None
        if image is None:
            return
        image = pygame.transform.rotate(pygame.transform.smoothscale_by(image, 0.45), -90)   # pointing right

        loop_width = WINDOW_WIDTH + 300
        x = (time // 3) % loop_width - 150
        y = WINDOW_HEIGHT - 170 + int(10 * math.sin(time / 250))   # small wiggle, like a drift
        for i in range(1, 6):
            # drift lines behind the car, shorter and darker the further they are
            length = 40 - i * 5
            line_y = y - 12 + i * 5
            pygame.draw.line(self.screen, COLOR_PANEL_BORDER, (x - 30 - i * 12, line_y),
                             (x - 30 - i * 12 - length, line_y), 2)
        self.screen.blit(image, image.get_rect(center=(x, y)))

    def _draw_racing(self, model: GameModel) -> None:
        """Draws the race: the HUD band at the top, and under it the circuit with the cars on top of it"""
        if model.circuit is None:
            return

        self.track_surface.fill(COLOR_BG)
        self.circuit_renderer.draw(self.track_surface, model.circuit)
        self.skid_marks.update(model.cars)   # skid marks: drawn before the cars so they appear under them
        self.skid_marks.draw(self.track_surface)    # skid marks
        self._draw_track_objects(model)   # bananas and bombs: on the road, under the cars
        for car in self.cars:
            car.draw(self.track_surface)
        self.screen.blit(self.track_surface, (0, HUD_HEIGHT))

        self.hud.draw(self.screen, model.cars, [player.name for player in model.players], model.race, model.race_frames)

    def _draw_badge(self, center: tuple[int, int], key_name: str) -> None:
        """Round button of the bottom right corner, with the name of its key on its left"""
        pygame.draw.circle(self.screen, COLOR_BG, center, 18)
        pygame.draw.circle(self.screen, COLOR_PANEL_BORDER, center, 18, 3)
        key = self.small_font.render(key_name, False, COLOR_TEXT)
        self.screen.blit(key, key.get_rect(midright=(center[0] - 24, center[1])))

    def _draw_info_badge(self) -> None:
        """Small "i" in the bottom right corner, to remind the players that F1 shows the rules"""
        center = (WINDOW_WIDTH - 36, WINDOW_HEIGHT - 36)
        self._draw_badge(center, "F1")
        letter = self.hint_font.render("i", False, COLOR_TEXT)
        self.screen.blit(letter, letter.get_rect(center=center))

    def _draw_sound_badge(self) -> None:
        """Speaker on the left of the "i": F2 turns the sounds off (the speaker is crossed out) or on"""
        cx, cy = WINDOW_WIDTH - 100, WINDOW_HEIGHT - 36
        self._draw_badge((cx, cy), "F2")
        # speaker: a small box and a cone opening to the right
        pygame.draw.rect(self.screen, COLOR_TEXT, (cx - 9, cy - 3, 5, 7))
        pygame.draw.polygon(self.screen, COLOR_TEXT, [(cx - 5, cy - 3), (cx + 1, cy - 8), (cx + 1, cy + 8), (cx - 5, cy + 4)])
        if self.muted:
            # red cross over the speaker
            pygame.draw.line(self.screen, (255, 70, 70), (cx - 11, cy - 11), (cx + 11, cy + 11), 3)
        else:
            # one sound wave in front of the cone
            pygame.draw.arc(self.screen, COLOR_TEXT, (cx - 2, cy - 7, 12, 14), -1.0, 1.0, 2)

    def change_theme(self, direction: int) -> None:
        """Selects the next (+1) or previous (-1) theme, looping at the ends"""
        self.theme_index = (self.theme_index + direction) % len(self.themes)
        self.set_theme(self.themes[self.theme_index])

    def move_car_focus(self, direction: int) -> bool:
        """Goes to the next (+1) or previous (-1) step of the car menu.
        Returns False if there is no step in that direction (the focus does not move)"""
        new_focus = self.car_focus + direction
        if new_focus < 0 or new_focus >= len(self.car_rows):
            return False
        self.car_focus = new_focus
        return True

    def move_rules_page(self, direction: int) -> bool:
        """Goes to the next (+1) or previous (-1) page of the rules.
        Returns False if there is no page in that direction (the page does not change)"""
        new_page = self.rules_page + direction
        if new_page < 0 or new_page >= len(RULES_PAGES):
            return False
        self.rules_page = new_page
        return True

    def reset_rules_page(self, back_to: str | None = None) -> None:
        """The rules always start on their first page (the controls).
        back_to: the screen where F1 was pressed, None before the first race"""
        self.rules_page = 0
        self.rules_back_to = back_to

    def toggle_quit_choice(self) -> None:
        """Switches the selected button of the quit window between Yes and No (if player Esc during the game)"""
        self.quit_yes = not self.quit_yes

    def reset_quit_choice(self) -> None:
        """Selects No again before the quit window is shown"""
        self.quit_yes = False

    def reset_car_focus(self) -> None:
        """Starts the car menu again from its first step"""
        self.car_focus = 0

    def get_focused_row(self) -> tuple[int, str]:
        """Returns the highlighted row of the car menu: (player_i, step)"""
        return self.car_rows[self.car_focus]

    def set_cars(self, cars: list[Car]) -> None:
        """ Sets the cars at the start of each new race based on the players choice"""
        self.skid_marks.clear()   # skid marks: new race starts with no marks
        self.cars = []
        self.drift_frames = []
        self.last_health = []
        self.impact_wait = []
        for car in cars :
            self.cars.append(CarSprite(self.assets, car))
            self.drift_frames.append(0)
            self.last_health.append(car.health)
            self.impact_wait.append(0)

    def _draw_theme_choice(self, model: GameModel) -> None:
        """Draws the theme menu: one tile of each terrain with the selected theme, and its name"""
        cx = WINDOW_WIDTH // 2

        self._draw_title("Theme choice")

        current_theme = self.themes[self.theme_index]

        if current_theme is None :
            name = "Colors"
        else :
            name = current_theme.name

        # the theme's tiles, in one centered row
        y = 350
        gap = 10  # pixels between two tiles
        nb_tiles = len(TERRAIN_TYPES)
        # n tiles have only n - 1 gaps between them
        row_width = nb_tiles * TILE_SIZE + (nb_tiles - 1) * gap
        x = cx - row_width // 2  # to center: middle of the window - half of the row
        for i, terrain in enumerate(TERRAIN_TYPES):
            tile_x = x + i * (TILE_SIZE + gap)
            self.circuit_renderer.draw_terrain(self.screen, terrain, tile_x, y)
            #the object of this terrain on top of its ground (ex: a tree on a forest wall), centered on the tile
            if current_theme is not None:
                obj = current_theme.get_object_image(terrain)
                if obj is not None:
                    self.screen.blit(obj, obj.get_rect(center=(tile_x + TILE_SIZE // 2, y + TILE_SIZE // 2)))
            #outline so the dark tiles (void) can still be seen on the dark background
            pygame.draw.rect(self.screen, COLOR_HINT, (tile_x, y, TILE_SIZE, TILE_SIZE), 2)

        theme_name = self.font.render(f"<   Theme : {name}   >", False, COLOR_ACCENT)
        self.screen.blit(theme_name, theme_name.get_rect(center=(cx, 500)))

        self._draw_hint("Left/Right : change   ·   Enter : confirm   ·   Esc : back")

    def _draw_circuit_choice(self, model: GameModel) -> None:
        """Draws the circuit menu: a preview of the selected circuit, its name and the number of laps"""
        cx = WINDOW_WIDTH // 2

        self._draw_title("Circuit choice")
        current_circuit = model.get_circuit_name()

        # preview zone between the title and the circuit name
        rect = pygame.Rect(0, 0, PREVIEW_WIDTH, PREVIEW_HEIGHT)
        rect.center = (cx, 330)

        preview = self._get_preview(current_circuit)
        if preview is not None:
            self.screen.blit(preview, rect.topleft)
        else:
            # no screenshot yet for this circuit: empty panel instead
            pygame.draw.rect(self.screen, COLOR_PANEL, rect, border_radius=8)
            no_preview = self.hint_font.render("No preview", False, COLOR_HINT)
            self.screen.blit(no_preview, no_preview.get_rect(center=rect.center))

        pygame.draw.rect(self.screen, COLOR_PANEL_BORDER, rect, 2, border_radius=8)

        circuit_name = self.font.render(f"<   Circuit : {current_circuit}   >", False, COLOR_ACCENT)
        self.screen.blit(circuit_name, circuit_name.get_rect(center=(cx, 500)))

        self._draw_laps_choice(model.nb_laps, cx, 580)

        self._draw_hint("Left/Right : change circuit   ·   Up/Down : laps   ·   Enter : confirm   ·   Esc : back")

    def _draw_laps_choice(self, nb_laps: int, cx: int, cy: int) -> None:
        """Draws the number of laps in a box, with an up arrow and a down arrow around the number.
        An arrow is soft when the number can't go further in its direction"""
        box = pygame.Rect(0, 0, 200, 80)
        box.center = (cx, cy)
        self._draw_box(box, False)

        label = self.font.render("Laps", False, COLOR_TEXT)
        self.screen.blit(label, label.get_rect(center=(box.x + 65, cy)))

        nb_x = box.right - 55 #x center of the number and of its arrows
        number = self.font.render(str(nb_laps), False, COLOR_ACCENT)
        self.screen.blit(number, number.get_rect(center=(nb_x, cy)))

        # (is the arrow pointing up, can the number move that way)
        for is_up, can_move in [(True, nb_laps < MAX_LAPS), (False, nb_laps > MIN_LAPS)]:
            if can_move:
                color = COLOR_ACCENT
            else:
                color = COLOR_HINT
            #triangle: the tip, then the 2 corners of its base
            if is_up:
                tip_y, base_y = cy - 30, cy - 22
            else:
                tip_y, base_y = cy + 30, cy + 22
            pygame.draw.polygon(self.screen, color, [(nb_x, tip_y), (nb_x - 8, base_y), (nb_x + 8, base_y)])

    def _draw_car_choice(self, model: GameModel) -> None:
        """Draws the car menu: Player 1 on the left, Player 2 on the right.
        Each player has a name box and a car panel, filled step by step"""
        self._draw_title("Car choice")

        # center x of each player: a quarter and three quarters of the window
        player_centers = [WINDOW_WIDTH // 4, WINDOW_WIDTH * 3 // 4]
        for player_index, cx in enumerate(player_centers):
            self._draw_player_choice(model, player_index, cx)

        #update the hint depending on the step
        _, row = self.get_focused_row()
        if row == "name":
            self._draw_hint("Type your name   ·   Backspace : erase   ·   Enter : confirm   ·   Esc : back")
        else:
            self._draw_hint("Left/Right : change   ·   Enter : confirm   ·   Esc : back")

    def _draw_player_choice(self, model: GameModel, player_index: int, cx: int) -> None:
        """Draws the name box and the car panel of one player"""
        player = model.players[player_index]
        design = player.get_design(model.car_catalogue)
        car_type, color = design.split("/") #ex: "sedan/orange" -> "sedan", "orange"

        #index in self.car_rows of each step of this player (dict comprehension)
        # ex. for p 1 : {"name": 3, "type": 4, "color": 5}
        steps = {kind: index for index, (row_player, kind) in enumerate(self.car_rows) if row_player == player_index}

        # name box, apart from the car panel
        name_box = pygame.Rect(0, 0, 400, 60)
        name_box.center = (cx, 240)
        self._draw_box(name_box, self.car_focus == steps["name"])

        if player.name == "":
            # nothing typed yet: the default name is shown in a softer color
            name_text, name_color = player.default_name, COLOR_HINT
        else:
            name_text, name_color = player.name, self._step_color(steps["name"])

        if self.car_focus == steps["name"]:
            name_text = player.name + "_"  #cursor while typing
            name_color = COLOR_ACCENT
        name_surf = self.font.render(name_text, False, name_color)
        self.screen.blit(name_surf, name_surf.get_rect(center=name_box.center))

        #car panel: image, then the type line and the color line
        panel = pygame.Rect(0, 0, 400, 320)
        panel.center = (cx, 450)
        self._draw_box(panel, self.car_focus in (steps["type"], steps["color"]))

        car_image = self._get_car_image(design)
        if car_image is not None:
            self.screen.blit(car_image, car_image.get_rect(center=(cx, 390)))

        for kind, text, y in [("type", car_type, 520), ("color", color, 565)]:
            if self.car_focus == steps[kind]:
                text = f"<   {text}   >" #arrows only on the step being chosen
            surf = self.font.render(text, False, self._step_color(steps[kind]))
            self.screen.blit(surf, surf.get_rect(center=(cx, y)))

    def _step_color(self, step: int) -> tuple[int, int, int]:
        """Text color of a step of the car menu: accent if it is the current step,
        normal if it is already confirmed, soft if it comes later"""
        if step == self.car_focus:
            return COLOR_ACCENT
        if step < self.car_focus:
            return COLOR_TEXT
        return COLOR_HINT

    def _draw_box(self, rect: pygame.Rect, active: bool) -> None:
        """Draws a menu panel, with an accent border if it holds the current step"""
        border_color = COLOR_ACCENT if active else COLOR_PANEL_BORDER
        pygame.draw.rect(self.screen, COLOR_PANEL, rect, border_radius=8)
        pygame.draw.rect(self.screen, border_color, rect, 2, border_radius=8)

    def _draw_quit_confirm(self) -> None:
        """Draws the "quit the race?" window over the race, with a Yes and a No button"""
        cx = WINDOW_WIDTH // 2
        cy = WINDOW_HEIGHT // 2
        self.screen.blit(self.dark_overlay, (0, 0))

        window = pygame.Rect(0, 0, 520, 240)
        window.center = (cx, cy)
        self._draw_box(window, False)

        question = self.font.render("Quit the race?", False, COLOR_ACCENT)
        self.screen.blit(question, question.get_rect(center=(cx, cy - 70)))
        warning = self.hint_font.render("The current race will be lost", False, COLOR_HINT)
        self.screen.blit(warning, warning.get_rect(center=(cx, cy - 30)))

        # (label, is it the Yes button, x center)
        for label, is_yes, x in [("Yes", True, cx - 110), ("No", False, cx + 110)]:
            button = pygame.Rect(0, 0, 160, 50)
            button.center = (x, cy + 50)

            selected = is_yes == self.quit_yes

            #in this window the selected button is pink and the other one blue
            border_color = COLOR_PANEL_BORDER if selected else COLOR_ACCENT
            pygame.draw.rect(self.screen, COLOR_PANEL, button, border_radius=8)
            pygame.draw.rect(self.screen, border_color, button, 2, border_radius=8)
            text = self.font.render(label, False, COLOR_PANEL_BORDER if selected else COLOR_TEXT)
            self.screen.blit(text, text.get_rect(center=button.center))

        self._draw_hint("Left/Right : choose   ·   Enter : confirm   ·   Esc : back to the race")

    def _draw_track_objects(self, model: GameModel) -> None:
        """Draws the bananas and bombs dropped by the items, and the explosions"""
        for track_object in model.track_objects:
            name = track_object.get_name()
            if name == "explosion":
                image = self.explosion_image
            else:
                image = self.item_images.get(name)
            if image is not None:
                self.track_surface.blit(image, image.get_rect(center=(track_object.x, track_object.y)))

    def _draw_rules(self, model: GameModel) -> None:
        """Draws the current page of the rules over the race: controls, how to play, blocks and items"""
        self.screen.blit(self.dark_overlay, (0, 0))
        window = pygame.Rect(20, 20, WINDOW_WIDTH - 40, WINDOW_HEIGHT - 40)
        self._draw_box(window, False)

        title = self.font.render(RULES_PAGES[self.rules_page], False, COLOR_ACCENT)
        self.screen.blit(title, title.get_rect(center=(window.centerx, window.top + 35)))
        page = self.small_font.render(f"page {self.rules_page + 1} / {len(RULES_PAGES)}", False, COLOR_HINT)
        self.screen.blit(page, page.get_rect(topright=(window.right - 20, window.top + 15)))

        if self.rules_page == 0:
            self._draw_controls_page(model, window)
        elif self.rules_page == 1:
            self._draw_how_to_play_page(model, window)
        elif self.rules_page == 2:
            self._draw_legend_page(window, TERRAIN_SECTIONS)
        else:
            self._draw_legend_page(window, LEGEND_SECTIONS)

        is_last = self.rules_page == len(RULES_PAGES) - 1
        if self.rules_back_to is None:
            enter_text = "start the race" if is_last else "next page"
            hint_text = f"Enter : {enter_text}   ·   Tab : skip   ·   Esc : back"
        else:
            # opened with F1: closing them goes back to the screen where F1 was pressed
            enter_text = "close" if is_last else "next page"
            hint_text = f"Enter : {enter_text}   ·   Esc : back   ·   F1 : close the rules"
        hint = self.hint_font.render(hint_text, False, COLOR_HINT)
        self.screen.blit(hint, hint.get_rect(center=(window.centerx, window.bottom - 28)))

    def _draw_controls_page(self, model: GameModel, window: pygame.Rect) -> None:
        """Page 1: the car, the name and the keyboard map of each player, side by side"""
        for player, x in [(0, window.left + window.width // 4), (1, window.right - window.width // 4)]:
            car = self._get_car_image(model.players[player].get_design(model.car_catalogue))
            if car is not None:
                car = pygame.transform.rotate(pygame.transform.smoothscale_by(car, 0.5), -90)
                self.screen.blit(car, car.get_rect(center=(x, window.top + 140)))
            name = self.font.render(model.players[player].name, False, COLOR_PANEL_BORDER)
            self.screen.blit(name, name.get_rect(center=(x, window.top + 210)))
            self._draw_keyboard(KEYBOARD_MAPS[player], x, window.top + 260)

        tips = [
            "Hold brake while turning to drift",
            "Respawn sends you back to your last checkpoint",
            "Esc during the race pauses the game, F2 turns the sound off or on",
        ]
        y = window.top + 540
        for tip in tips:
            text = self.hint_font.render(tip, False, COLOR_TEXT)
            self.screen.blit(text, text.get_rect(center=(window.centerx, y)))
            y += 34

    def _draw_how_to_play_page(self, model: GameModel, window: pygame.Rect) -> None:
        """Page 2: 6 rule cards with a picture each, then the HUD with a caption under each part"""
        rules = [
            (self._rule_icon(["blocks/finish"]), f"Be the first to finish {model.nb_laps} laps"),
            (self._rule_icon(["blocks/checkpoint", "->", "blocks/finish"]),
             "Cross every checkpoint, then the finish line, or the lap won't count"),
            (self._rule_icon(["void", "->", "blocks/checkpoint"]),
             "Fall in the void and you go back to your last checkpoint"),
            (self._rule_icon(["grass", "ice"]), "Brake while turning to drift. Grass and ice are slippery"),
            (self._hearts_icon(), "Walls, bumps, barrels, bombs and water cost hearts. Fewer hearts = lower top speed"),
            (self._rule_icon(["blocks/repair", "items/star"]),
             "A repair station gives your hearts back, the star makes you invincible"),
        ]
        card_width = (window.width - 40 - 2 * RULE_CARD_GAP) // 3
        for i, (icon, text) in enumerate(rules):
            row, col = divmod(i, 3)
            card = pygame.Rect(window.left + 20 + col * (card_width + RULE_CARD_GAP),
                               window.top + 70 + row * (RULE_CARD_HEIGHT + RULE_CARD_GAP),
                               card_width, RULE_CARD_HEIGHT)
            self._draw_rule_card(i + 1, icon, text, card)
        if model.race is None:
            return   # opened from a menu before any race: there is no HUD to show yet
        self._draw_hud_preview(model, window, window.top + 70 + 2 * (RULE_CARD_HEIGHT + RULE_CARD_GAP) + 10)

    def _draw_legend_page(self, window: pygame.Rect, sections: list) -> None:
        """Page 3 and 4: what every terrain, or every block, item and trap does, with its picture"""
        column_width = (window.width - 40) // 3
        y = window.top + 70
        for section_title, entries in sections:
            title = self.hint_font.render(section_title, False, COLOR_PANEL_BORDER)
            self.screen.blit(title, (window.left + 20, y))
            y += 34
            for i, (picture, name, effect) in enumerate(entries):
                row, col = divmod(i, 3)
                cell = pygame.Rect(window.left + 20 + col * column_width, y + row * LEGEND_ROW_HEIGHT,
                                   column_width - 10, LEGEND_ROW_HEIGHT - 8)
                self._draw_legend_entry(self._picture(picture, LEGEND_ICON_SIZE), name, effect, cell)
            y += ((len(entries) + 2) // 3) * LEGEND_ROW_HEIGHT + 14

    def _draw_legend_entry(self, icon: pygame.Surface, name: str, effect: str, cell: pygame.Rect) -> None:
        """One block, item or trap: its picture on the left, its name and what it does on the right"""
        pygame.draw.rect(self.screen, COLOR_BG, cell, border_radius=8)
        self.screen.blit(icon, icon.get_rect(midleft=(cell.left + 8, cell.centery)))
        text_x = cell.left + LEGEND_ICON_SIZE + 18
        name_surf = self.hint_font.render(name, False, COLOR_TEXT)
        self.screen.blit(name_surf, (text_x, cell.top + 2))
        y = cell.top + 26
        for line in self._wrap_text(effect, self.small_font, cell.right - text_x - 6):
            line_surf = self.small_font.render(line, False, COLOR_HINT)
            self.screen.blit(line_surf, (text_x, y))
            y += 16

    def _draw_hud_preview(self, model: GameModel, window: pygame.Rect, top: int) -> int:
        """Draws the real HUD band, a bit smaller, with a caption under each part of player 1's panel.
        Returns the y just under the captions"""
        band = pygame.Surface((WINDOW_WIDTH, HUD_HEIGHT))
        self.hud.draw(band, model.cars, [player.name for player in model.players], model.race, 0)
        scale = (window.width - 40) / WINDOW_WIDTH
        band = pygame.transform.smoothscale(band, (int(WINDOW_WIDTH * scale), int(HUD_HEIGHT * scale)))
        left = window.left + 20
        self.screen.blit(band, (left, top))

        # x of each part in the HUD band (see Hud._draw_panel), caption under it
        panel_x = HUD_MARGIN
        # (x, caption, level): captions next to each other go on 2 levels so they don't overlap
        # (SPEED, GRIP, ITEM and TRAPS are already written in the HUD, so they have no caption)
        parts = [
            (panel_x + 127, "lap", 0),
            (panel_x + 72, "hearts", 1),
            (panel_x + 228, "checkpoint flags", 0),
            (panel_x + 337, "speed and direction", 1),
            (WINDOW_WIDTH // 2, "race time", 0),
        ]
        band_bottom = top + band.get_height()
        for x, caption, level in parts:
            x = left + int(x * scale)
            caption_y = band_bottom + 8 + level * 20
            pygame.draw.line(self.screen, COLOR_HINT, (x, band_bottom - 4), (x, caption_y))
            caption_surf = self.small_font.render(caption, False, COLOR_HINT)
            self.screen.blit(caption_surf, caption_surf.get_rect(midtop=(x, caption_y)))

        note = self.small_font.render("grey flag = checkpoint still to cross   ·   green flag = crossed this lap   ·   "
                                      "item = the item you hold   ·   traps = traps left", False, COLOR_TEXT)
        self.screen.blit(note, note.get_rect(midtop=(window.centerx, band_bottom + 54)))
        return band_bottom + 70

    def _draw_rule_card(self, number: int, icon: pygame.Surface, text: str, rect: pygame.Rect) -> None:
        """Draws one rule of the rules window: its number, its picture on top and its text under it"""
        pygame.draw.rect(self.screen, COLOR_BG, rect, border_radius=8)
        pygame.draw.rect(self.screen, COLOR_PANEL_BORDER, rect, 1, border_radius=8)

        number_surf = self.font.render(f"{number}.", False, COLOR_ACCENT)
        self.screen.blit(number_surf, (rect.left + 10, rect.top + 6))
        self.screen.blit(icon, icon.get_rect(midtop=(rect.centerx, rect.top + 12)))

        y = rect.top + 12 + RULE_ICON_SIZE + 10
        for line in self._wrap_text(text, self.hint_font, rect.width - 20):
            line_surf = self.hint_font.render(line, False, COLOR_TEXT)
            self.screen.blit(line_surf, line_surf.get_rect(midtop=(rect.centerx, y)))
            y += line_surf.get_height() - 2

    @staticmethod
    def _wrap_text(text: str, font: pygame.font.Font, max_width: int) -> list[str]:
        """Cuts a text into lines no wider than max_width, without cutting words"""
        lines = []
        current = ""
        for word in text.split():
            attempt = f"{current} {word}" if current else word
            if font.size(attempt)[0] <= max_width:
                current = attempt
            else:
                lines.append(current)
                current = word
        lines.append(current)
        return lines

    def _picture(self, part: str, size: int) -> pygame.Surface:
        """Square picture of one thing of the game: a terrain ("grass"), a block on a road tile
        ("blocks/boost") or an item image alone ("items/star")"""
        if part.startswith("items/"):
            picture = pygame.Surface((size, size), pygame.SRCALPHA)
            image = self.assets.get(part)
            if image is not None:
                # scale and not smoothscale: pixel art images, smoothscale would make them blurry
                picture.blit(pygame.transform.scale(image, (size, size)), (0, 0))
            return picture
        tile = pygame.Surface((TILE_SIZE, TILE_SIZE))
        if part in TERRAIN_TYPES:
            self.circuit_renderer.draw_terrain(tile, part, 0, 0)
        else:
            self.circuit_renderer.draw_terrain(tile, "road", 0, 0)
            self.circuit_renderer._draw_block(tile, part.removeprefix("blocks/"), 0, 0)
        return pygame.transform.smoothscale(tile, (size, size))

    def _rule_icon(self, parts: list[str]) -> pygame.Surface:
        """Picture of a rule made of pictures of the game from left to right (see _picture),
        "->" draws an arrow between two of them"""
        icon = pygame.Surface((RULE_ICON_WIDTH, RULE_ICON_SIZE), pygame.SRCALPHA)
        widths = [RULE_ICON_SIZE // 2 if part == "->" else RULE_ICON_SIZE for part in parts]
        x = (RULE_ICON_WIDTH - sum(widths) - 6 * (len(parts) - 1)) // 2
        for part, width in zip(parts, widths):
            if part == "->":
                mid = RULE_ICON_SIZE // 2
                pygame.draw.polygon(icon, COLOR_TEXT, [(x + 4, mid - 10), (x + width - 2, mid), (x + 4, mid + 10)])
            else:
                icon.blit(self._picture(part, RULE_ICON_SIZE), (x, 0))
            x += width + 6
        return icon

    def _hearts_icon(self) -> pygame.Surface:
        """Picture of the health: 3 full hearts and 2 lost ones, like in the HUD"""
        icon = pygame.Surface((RULE_ICON_WIDTH, RULE_ICON_SIZE), pygame.SRCALPHA)
        if self.hud.heart is None:
            return icon
        size = RULE_ICON_SIZE * 2 // 3
        full = pygame.transform.scale(self.hud.heart, (size, size))
        empty = pygame.transform.scale(self.hud.empty_heart, (size, size))
        x = (RULE_ICON_WIDTH - 5 * (size + 6)) // 2
        for i in range(5):
            icon.blit(full if i < 3 else empty, (x + i * (size + 6), (RULE_ICON_SIZE - size) // 2))
        return icon

    def _draw_keyboard(self, keys: list[tuple], center_x: int, top: int) -> None:
        """Draws keys placed like on a real keyboard, with what each one does written under it.
        keys: (text on the key, action, column, row, width in keys), see KEYBOARD_MAPS"""
        step = KEY_SIZE + KEY_GAP
        nb_columns = max(col + width for _, _, col, _, width in keys)
        left = center_x - (nb_columns * step - KEY_GAP) // 2

        for text, action, col, row, width in keys:
            rect = pygame.Rect(left + col * step, top + row * KEY_ROW_HEIGHT,
                               width * step - KEY_GAP, KEY_SIZE)
            pygame.draw.rect(self.screen, COLOR_PANEL, rect, border_radius=6)
            pygame.draw.rect(self.screen, COLOR_ACCENT, rect, 2, border_radius=6)

            if text in ARROW_POINTS:
                # the font has no arrow characters, so the arrow is drawn as a triangle
                points = [(rect.centerx + px * 10, rect.centery + py * 10) for px, py in ARROW_POINTS[text]]
                pygame.draw.polygon(self.screen, COLOR_TEXT, points)
            else:
                label = self.hint_font.render(text, False, COLOR_TEXT)
                self.screen.blit(label, label.get_rect(center=rect.center))

            caption = self.small_font.render(action, False, COLOR_HINT)
            self.screen.blit(caption, caption.get_rect(midtop=(rect.centerx, rect.bottom + 2)))

    @staticmethod
    def _load_sound(file_name: str) -> pygame.mixer.Sound | None:
        """Loads assets/sounds/<file_name>, or returns None if there is no file or no sound card"""
        path = ASSETS_DIR / "sounds" / file_name
        if not path.exists():
            return None
        try:
            return pygame.mixer.Sound(str(path))
        except pygame.error:
            return None  # no sound card, or a file pygame can't read

    def _play(self, sound: pygame.mixer.Sound | None, loops: int = 0) -> None:
        """Plays a sound if it could be loaded (the game also works without sound) and the game is not muted
        loops: how many more times the sound is played after the first one, -1 to play it until it is stopped"""
        if sound is not None and not self.muted:
            sound.play(loops)

    def _update_race_sounds(self, model: GameModel) -> None:
        """Called every frame of the race: plays the skid sound while a car drifts,
        and the impact sound when a car loses HP (wall, other car, barrel or bomb)"""
        someone_drifts = False
        for i, car in enumerate(model.cars):
            if car.is_drifting:
                self.drift_frames[i] += 1
            else:
                self.drift_frames[i] = 0
            if self.drift_frames[i] >= SKID_MIN_FRAMES:
                someone_drifts = True

            if self.impact_wait[i] > 0:
                self.impact_wait[i] -= 1
            #the model does not say when a car hits something, but every hit removes HP
            if car.health < self.last_health[i] and self.impact_wait[i] == 0:
                self._play(self.impact_sound)
                self.impact_wait[i] = IMPACT_COOLDOWN
            self.last_health[i] = car.health

        #one skid sound for both cars, started once and looped while someone drifts
        if someone_drifts and not self.skid_playing:
            self._play(self.skid_sound, -1)
            self.skid_playing = True
        elif not someone_drifts:
            self._stop_skid()

    def _stop_skid(self) -> None:
        """Fades out the skid sound if it is playing"""
        if self.skid_playing and self.skid_sound is not None:
            self.skid_sound.fadeout(SKID_FADE_MS)
        self.skid_playing = False

    def toggle_mute(self) -> None:
        """Turns the sounds off, or back on. Turning them off also stops the sounds already playing"""
        self.muted = not self.muted
        #muting stops every sound and unmuting must start the skid loop again if a car drifts
        self.skid_playing = False
        # get_init is None when there is no sound card: nothing to stop then
        if self.muted and pygame.mixer.get_init():
            pygame.mixer.stop()

    def _draw_big_center_text(self, text: str, color: tuple[int, int, int]) -> None:
        """Draws a big text in the middle of the screen with a dark outline (countdown, GO!)"""
        center = (WINDOW_WIDTH // 2, WINDOW_HEIGHT // 2)
        outline = self.countdown_font.render(text, False, COLOR_BG)
        for dx, dy in [(-6, 0), (6, 0), (0, -6), (0, 6)]:
            self.screen.blit(outline, outline.get_rect(center=(center[0] + dx, center[1] + dy)))
        surf = self.countdown_font.render(text, False, color)
        self.screen.blit(surf, surf.get_rect(center=center))

    def _draw_finished(self, model: GameModel) -> None:
        """Draws the end screen of the race: a big title, the winner on the left
        and the other player on the right"""
        self.screen.blit(self.dark_overlay, (0, 0))

        winner = model.race.winner
        loser = 1 - winner #only 2 players: 0 -> 1 and 1 -> 0

        self._draw_winner_title(model.players[winner].name)

        cx = WINDOW_WIDTH // 2
        # (player, x center of their panel, is it the winner)
        for player, x, is_winner in [(winner, cx - 220, True), (loser, cx + 220, False)]:
            self._draw_result(model, player, x, is_winner)

        self._draw_hint("Enter : back to menu")

    def _draw_winner_title(self, name: str) -> None:
        """Draws "<name> wins!" in big letters with a pink shadow, between 2 waving flags"""
        cx = WINDOW_WIDTH // 2
        text = f"{name} wins!"

        #the shadow is the same text in pink, a few pixels lower right
        shadow = self.big_font.render(text, False, COLOR_PANEL_BORDER)
        self.screen.blit(shadow, shadow.get_rect(center=(cx + 4, 150 + 4)))
        title = self.big_font.render(text, False, COLOR_ACCENT)
        title_rect = title.get_rect(center=(cx, 150))
        self.screen.blit(title, title_rect)

        if len(self.finish_flags) == 2:
            #0 or 1 : which image of the flag, changes every FLAG_WAVE_MS
            frame = (pygame.time.get_ticks() // FLAG_WAVE_MS) % 2
            flag = self.finish_flags[frame]
            self.screen.blit(flag, flag.get_rect(midright=(title_rect.left - 20, 150)))
            #flipped so the right flag looks at the title too
            right_flag = pygame.transform.flip(flag, True, False)
            self.screen.blit(right_flag, right_flag.get_rect(midleft=(title_rect.right + 20, 150)))

    def _draw_result(self, model: GameModel, player: int, cx: int, is_winner: bool) -> None:
        """Draws the result panel of one player: car, name, total time or laps done, and the time of each lap.
        The winner has a blinking border and a floating car"""
        panel = pygame.Rect(0, 0, 400, 480)
        panel.center = (cx, 470)

        if is_winner:
            pygame.draw.rect(self.screen, COLOR_PANEL, panel, border_radius=8)
            #the border switches between the accent color and white
            if (pygame.time.get_ticks() // 400) % 2 == 0:
                border_color = COLOR_ACCENT
            else:
                border_color = COLOR_TEXT
            pygame.draw.rect(self.screen, border_color, panel, 4, border_radius=8)
            label, label_color = "WINNER", COLOR_ACCENT
            # sin goes from -1 to 1 and back: the car goes up and down by 3 pixels
            float_y = math.sin(pygame.time.get_ticks() / 300) * 3
        else:
            self._draw_box(panel, False)
            label, label_color = "2nd", COLOR_HINT
            float_y = 0

        label_surf = self.font.render(label, False, label_color)
        self.screen.blit(label_surf, label_surf.get_rect(center=(cx, panel.y + 30)))

        car_image = self._get_car_image(model.cars[player].design)
        if car_image is not None:
            self.screen.blit(car_image, car_image.get_rect(center=(cx, panel.y + 130 + float_y)))

        name_surf = self.font.render(model.players[player].name, False, COLOR_TEXT)
        self.screen.blit(name_surf, name_surf.get_rect(center=(cx, panel.y + 235)))

        if is_winner:
            # the race stops when the winner finishes, so race_frames is their total time
            info = f"Time : {format_time(model.race_frames)}"
            info_color = COLOR_ACCENT
        else:
            info = f"Laps : {len(model.lap_end_frames[player])}/{model.race.total_laps}"
            info_color = COLOR_TEXT
        info_surf = self.font.render(info, False, info_color)
        self.screen.blit(info_surf, info_surf.get_rect(center=(cx, panel.y + 275)))

        self._draw_lap_times(model, player, cx, panel.y + 320)

    def _draw_lap_times(self, model: GameModel, player: int, cx: int, y: int) -> None:
        """Draws the time of each finished lap of a player, one per line, from y going down"""
        lap_ends = model.lap_end_frames[player]
        if len(lap_ends) == 0:
            no_lap = self.hint_font.render("No lap finished", False, COLOR_HINT)
            self.screen.blit(no_lap, no_lap.get_rect(center=(cx, y)))
            return

        # time of each lap = end of this lap - end of the previous one (0 for the first lap)
        lap_start = 0
        for i, lap_end in enumerate(lap_ends):
            lap_surf = self.hint_font.render(f"Lap {i + 1} : {format_time(lap_end - lap_start)}", False, COLOR_HINT)
            self.screen.blit(lap_surf, lap_surf.get_rect(center=(cx, y)))
            lap_start = lap_end
            y += 24

    #helper functions
    def _get_preview(self, circuit_name: str) -> pygame.Surface | None:
        """Returns the preview image of the circuit with the chosen theme, scaled to the preview size, or None if there is no
        assets/circuits/<theme folder>/<circuit_name>.png ("colors" folder when no theme). The scaled image is kept in self.previews"""
        current_theme = self.themes[self.theme_index]
        if current_theme is None:
            folder = "colors"
        else:
            folder = current_theme.folder
        key = f"{folder}/{circuit_name}" #the theme is in the key, else we would keep the preview of the first theme
        if key not in self.previews:
            image = self.assets.get(f"circuits/{key}")
            if image is not None:
                image = pygame.transform.smoothscale(image, (PREVIEW_WIDTH, PREVIEW_HEIGHT))
            # None is stored too, so we don't search a missing image again every frame
            self.previews[key] = image
        return self.previews[key]

    def _get_car_image(self, design: str) -> pygame.Surface | None:
        """Returns the image of the car design scaled for the car menu, or None if there is no
        assets/cars/<design>.png. The scaled image is kept in self.car_images for the next frames"""
        if design not in self.car_images:
            image = self.assets.get(f"cars/{design}")
            if image is not None:
                # same height for every car, the width keeps the image proportions
                scale = CAR_PREVIEW_HEIGHT / image.get_height()
                image = pygame.transform.smoothscale_by(image, scale)
            self.car_images[design] = image
        return self.car_images[design]

    def _draw_title(self, text: str) -> None:
        """Draws the title of a screen, centered at the top"""
        cx = WINDOW_WIDTH // 2

        title_surf = self.font.render(
            text, False, COLOR_ACCENT)
        self.screen.blit(title_surf, title_surf.get_rect(center=(cx, 160)))

    def _draw_hint(self, text: str) -> None:
        """Draws the help text about the keys, centered at the bottom"""
        cx = WINDOW_WIDTH // 2
        cy = WINDOW_HEIGHT - 100
        hint_surf = self.hint_font.render(text, False, COLOR_HINT)
        self.screen.blit(hint_surf, hint_surf.get_rect(center=(cx, cy)))
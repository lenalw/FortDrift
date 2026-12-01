import pygame
from constants import (
    WINDOW_WIDTH, WINDOW_HEIGHT, TILE_SIZE,
    COLOR_BG, COLOR_TEXT, COLOR_ACCENT, COLOR_PANEL, COLOR_PANEL_BORDER,
    COLOR_HINT, GameState, FONT_PATH, FONT_SIZE, HINT_FONT_SIZE, TERRAIN_TYPES,
    PREVIEW_WIDTH, PREVIEW_HEIGHT
)
from model.car import Car
from model.game_model import GameModel
from view.asset_manager import AssetManager
from view.circuit_renderer import CircuitRenderer
from view.car_view import CarSprite
from view.forest_theme import ForestTheme
from view.city_theme import CityTheme
from view.theme import Theme
from view.hud import Hud
from view.skid_marks import SkidMarks   # ~~ Sabby : skid marks, fading tire marks while drifting (test feature, see view/skid_marks.py)

class GameView:

    def __init__(self, screen: pygame.Surface) -> None:
        self.screen = screen
        self.font = pygame.font.Font(FONT_PATH, FONT_SIZE)
        self.hint_font = pygame.font.Font(FONT_PATH, HINT_FONT_SIZE)
        self.assets = AssetManager()
        self.circuit_renderer = CircuitRenderer(self.assets)

        self.themes = [None, ForestTheme(self.assets), CityTheme(self.assets)]
        self.theme_index = 0 #None default, will be chosen by the user

        self.cars = []

        # circuit name -> preview image already scaled, so we scale each image only once
        self.previews = dict()
        self.hud = Hud() # stats pop-up menu
        self.skid_marks = SkidMarks()   # skid marks: fading tire marks while drifting

    def set_theme(self, theme: Theme | None) -> None:
        """Sets the Theme chosen by the user (None uses the terrain colors)"""
        self.circuit_renderer.theme = theme

    def draw(self, model: GameModel) -> None:
        self.screen.fill(COLOR_BG)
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
        pygame.display.flip()

    def _draw_menu(self, model: GameModel) -> None:
        cx = WINDOW_WIDTH // 2

        self._draw_title("Jeu de course 2D")

        options = [("JOUER (Enter)", GameState.RACING),
                   ("QUITTER (Escape)", None)]
        for i, (label, _) in enumerate(options):
            y = 320 + i * 80
            rect = pygame.Rect(cx - 140, y - 25, 280, 50)
            pygame.draw.rect(self.screen, COLOR_PANEL, rect, border_radius=8)
            pygame.draw.rect(self.screen, COLOR_PANEL_BORDER,
                             rect, 2, border_radius=8)
            text_surf = self.font.render(
                label, False, COLOR_ACCENT if i == 0 else COLOR_TEXT)
            self.screen.blit(text_surf, text_surf.get_rect(center=rect.center))


    def _draw_racing(self, model: GameModel) -> None:
        if model.circuit is None:
            return
        
        self.circuit_renderer.draw(self.screen, model.circuit)
        self.skid_marks.update(model.cars)   # skid marks: drawn before the cars so they appear under them
        self.skid_marks.draw(self.screen)    # skid marks

        for car in self.cars:
            car.draw(self.screen)
        
        self.hud.draw(self.screen, model.cars, [player.name for player in model.players], model.race) # stats menu drawn after cars


    def change_theme(self, direction: int) -> None:
        self.theme_index = (self.theme_index + direction) % len(self.themes)
        self.set_theme(self.themes[self.theme_index])

    def set_cars(self, cars: list[Car]) -> None:
        """ Sets the cars at the start of each new race based on the players choice"""
        self.skid_marks.clear()   # skid marks: new race starts with no marks
        self.cars = []
        for car in cars :
            self.cars.append(CarSprite(self.assets, car))

    
    def _draw_theme_choice(self, model: GameModel) -> None:
        cx = WINDOW_WIDTH // 2
        
        self._draw_title("Theme choice")

        current_theme = self.themes[self.theme_index]
    
        if current_theme is None : 
            name = "Colors"
        else : 
            name = current_theme.name

        # the theme's tiles
        y = 350
        x = cx - (len(TERRAIN_TYPES) * (TILE_SIZE)) // 2 # to center : middle - full larger of the blocks put one next to another
        i = 0
        for i, terrain in enumerate(TERRAIN_TYPES) : 
            self.circuit_renderer.draw_terrain(self.screen, terrain, x + i * (TILE_SIZE + 10), y)

        theme_name = self.font.render(f"<   Theme : {name}   >", False, COLOR_ACCENT)
        self.screen.blit(theme_name, theme_name.get_rect(center=(cx, 500)))

        self._draw_hint("Left/Right : change   ·   Enter : confirm   ·   Esc : back")

  
    def _draw_circuit_choice(self, model: GameModel) -> None:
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

        self._draw_hint("Left/Right : change circuit   ·   Enter : confirm   ·   Esc : back")

        

    def _draw_car_choice(self, model: GameModel) -> None:
        cx = WINDOW_WIDTH // 2
                
        self._draw_title("Car choice")

        #if model.car.type is None :
        #    title_surf = self.font.render(
        #            "Choose your car's type", False, COLOR_ACCENT)
        #    self.screen.blit(title_surf, title_surf.get_rect(center=(cx, 200)))
        #else : 
        #    title_surf = self.font.render(
        #            "Choose your car's color", False, COLOR_ACCENT)
        #    self.screen.blit(title_surf, title_surf.get_rect(center=(cx, 200)))

        
        self._draw_hint("Player 1 first, then Player 2   ·   Left/Right : change   ·   Enter : confirm")

    
    def _draw_finished(self, model: GameModel) -> None:
        cx = WINDOW_WIDTH // 2
        
        self._draw_title("Party finished")

        self._draw_hint("Enter : back to menu")
         
         

    #helper functions
    def _get_preview(self, circuit_name: str) -> pygame.Surface | None:
        """Returns the preview image of the circuit scaled to the preview size, or None if there is no
        assets/previews/<circuit_name>.png. The scaled image is kept in self.previews for the next frames"""
        if circuit_name not in self.previews:
            image = self.assets.get(f"previews/{circuit_name}")
            if image is not None:
                image = pygame.transform.smoothscale(image, (PREVIEW_WIDTH, PREVIEW_HEIGHT))
            # None is stored too, so we don't search a missing image again every frame
            self.previews[circuit_name] = image
        return self.previews[circuit_name]

    def _draw_title(self, text: str) -> None:
        cx = WINDOW_WIDTH // 2
                         
        title_surf = self.font.render(
            text, False, COLOR_ACCENT)
        self.screen.blit(title_surf, title_surf.get_rect(center=(cx, 160)))

    def _draw_hint(self, text: str) -> None:
        cx = WINDOW_WIDTH // 2
        cy = WINDOW_HEIGHT - 100
        hint_surf = self.hint_font.render(text, False, COLOR_HINT)
        self.screen.blit(hint_surf, hint_surf.get_rect(center=(cx, cy)))
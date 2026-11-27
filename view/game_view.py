import pygame
from constants import (
    WINDOW_WIDTH, WINDOW_HEIGHT, TILE_SIZE,
    COLOR_BG, COLOR_TEXT, COLOR_ACCENT, COLOR_PANEL, COLOR_PANEL_BORDER,
    GameState, FONT_PATH, TERRAIN_TYPES
)
from model.game_model import GameModel
from view.asset_manager import AssetManager
from view.circuit_renderer import CircuitRenderer
from view.car_view import CarSprite
from view.forest_theme import ForestTheme
from view.city_theme import CityTheme

class GameView:

    def __init__(self, screen: pygame.Surface):
        self.screen = screen
        self.font = pygame.font.Font(FONT_PATH, 30)
        self.assets = AssetManager()
        self.circuit_renderer = CircuitRenderer(self.assets)

        self.themes = [None, ForestTheme(self.assets), CityTheme(self.assets)]
        self.theme_index = 0 #None default, will be chosen by the user

        self.cars = []

    def set_theme(self, theme) -> None:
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
        
        for car in self.cars:
            car.draw(self.screen)


    def change_theme(self, direction):
        self.theme_index = (self.theme_index + direction) % len(self.themes)
        self.set_theme(self.themes[self.theme_index])

    def set_cars(self, cars):
        """ Sets the cars at the start of each new race based on the players choice"""
        self.cars = []
        for car in cars : 
            self.cars.append(CarSprite(self.assets, car))

    
    def _draw_theme_choice(self, model):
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

        self._draw_hint("Left/Right : change · Enter : confirm · Esc : back ")

  
    def _draw_circuit_choice(self, model):
        self._draw_title("Circuit choice")
        
        self._draw_hint("Use the arrows of your keyboard to switch circuits and Enter to confirm your choice")

        

    def _draw_car_choice(self, model):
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

        
        self._draw_hint("Use the arrows of your keyboard to switch between car types and colors and Enter to confirm your choice. The player 1 chooses his car type and color first. Once he presses enter, the players 2 turn is on.")

    
    def _draw_finished(self, model):
        cx = WINDOW_WIDTH // 2
        
        self._draw_title("Party finished")


        self._draw_hint("Use the arrows of your keyboard to switch themes and Enter to confirm your choice")
         
         

    #helper functions
    def _draw_title(self, text):
        cx = WINDOW_WIDTH // 2
                         
        title_surf = self.font.render(
            text, False, COLOR_ACCENT)
        self.screen.blit(title_surf, title_surf.get_rect(center=(cx, 160)))

    def _draw_hint(self, text):
        cx = WINDOW_WIDTH // 2
        cy = WINDOW_HEIGHT - 100
        title_surf = self.font.render(
            text, False, COLOR_ACCENT)
        self.screen.blit(title_surf, title_surf.get_rect(center=(cx, cy)))
import pygame
from constants import (
    WINDOW_WIDTH, WINDOW_HEIGHT, TILE_SIZE,
    COLOR_BG, COLOR_TEXT, COLOR_ACCENT, COLOR_PANEL, COLOR_PANEL_BORDER,
    GameState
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
        self.font = pygame.font.SysFont("Arial", 24)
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
        elif model.state == GameState.RACING:
            self._draw_racing(model)
        pygame.display.flip()

    def _draw_menu(self, model: GameModel) -> None:
        cx = WINDOW_WIDTH // 2

        title_surf = self.font.render(
            "Jeu de course 2D", True, COLOR_ACCENT)
        self.screen.blit(title_surf, title_surf.get_rect(center=(cx, 160)))

        current_theme = self.themes[self.theme_index]

        if current_theme is None : 
            name = "Couleur"
        else : 
            name = current_theme.name
        theme_name = self.font.render(f"Theme : {name}", True, COLOR_ACCENT)
        self.screen.blit(theme_name, theme_name.get_rect(center=(cx, 500)))


        options = [("JOUER (Enter)", GameState.RACING),
                   ("QUITTER (Escape)", None)]
        for i, (label, _) in enumerate(options):
            y = 320 + i * 80
            rect = pygame.Rect(cx - 140, y - 25, 280, 50)
            pygame.draw.rect(self.screen, COLOR_PANEL, rect, border_radius=8)
            pygame.draw.rect(self.screen, COLOR_PANEL_BORDER,
                             rect, 2, border_radius=8)
            text_surf = self.font.render(
                label, True, COLOR_ACCENT if i == 0 else COLOR_TEXT)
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
        self.set_cars = []
        for car in cars : 
            self.cars.append(CarSprite(self.assets, car))
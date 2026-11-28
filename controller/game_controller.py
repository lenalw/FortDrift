import pygame
import sys
from constants import (
    WINDOW_WIDTH, WINDOW_HEIGHT, FPS,
    GameState
)
from model.game_model import GameModel
from view.game_view import GameView
from controller.input_handler import InputHandler, PLAYER_1_KEYS, PLAYER_2_KEYS


class GameController:

    def __init__(self):
        self.screen = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT))
        self.clock = pygame.time.Clock()
        self.model = GameModel()
        self.view = GameView(self.screen)
        self.input_handlers = [InputHandler(PLAYER_1_KEYS), InputHandler(PLAYER_2_KEYS)]  # one per player, same order as model.cars
        self.running = True

    def run(self) -> None:
        while self.running:
            self.handle_events()
            self.update()
            self.render()
            self.clock.tick(FPS)

    def handle_events(self) -> None:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.quit()

            elif event.type == pygame.KEYDOWN:
                self.handle_keydown(event.key)

    def handle_keydown(self, key: int) -> None:
        """ """
        state = self.model.state
        if state == GameState.MENU:
            self.handle_menu_key(key)
        
        elif state == GameState.THEME:
            self.handle_theme_key(key)
        
        elif state == GameState.CIRCUIT:
            self.handle_circuit_key(key)
        
        elif state == GameState.CAR:
            self.handle_car_key(key)
                                
        elif state == GameState.RACING:
            self.handle_racing_key(key)
    
    def handle_racing_key(self, key: int) -> None:
        if key == pygame.K_ESCAPE:
            self.model.state = GameState.MENU # ESC go back to the menu instead:
    
    def handle_menu_key(self, key: int) -> None:
        if key == pygame.K_RETURN:
            self.model.state = GameState.THEME
        elif key == pygame.K_ESCAPE:
            self.quit()
        
    def handle_theme_key(self, key: int) -> None:
        if key == pygame.K_LEFT:
            self.view.change_theme(-1)
        elif key == pygame.K_RIGHT:
            self.view.change_theme(1)

        elif key == pygame.K_ESCAPE:
            self.model.state = GameState.MENU
            
        elif key == pygame.K_RETURN:
            self.model.state = GameState.CIRCUIT

    def handle_circuit_key(self, key: int) -> None:
        #~~ Lena : fonction  change_circuit à ajouter dans model   
        if key == pygame.K_LEFT:
            self.model.change_circuit(-1)
        elif key == pygame.K_RIGHT:
            self.model.change_circuit(1)

        elif key == pygame.K_ESCAPE:
            self.model.state = GameState.THEME

        elif key == pygame.K_RETURN:
            self.model.state = GameState.CAR

    def handle_car_key(self, key: int) -> None:
        #~~ Lena : fonction  change_car ou un truc du genre à ajouter dans model   
        if key == pygame.K_LEFT:
            self.model.change_car(-1)
        elif key == pygame.K_RIGHT:
            self.model.change_car(1)

        elif key == pygame.K_ESCAPE:
            self.model.state = GameState.CIRCUIT

        elif key == pygame.K_RETURN:
            self.model.load_circuit(self.model.get_circuit_name())
            self.view.set_cars(self.model.cars)
            self.model.state = GameState.RACING    

    def update(self) -> None:
        if self.model.state != GameState.RACING:
            return

        for car, handler in zip(self.model.cars, self.input_handlers):
            self.apply_input(car, handler.get_inputs())
        self.model.update()

    def apply_input(self, car, player_input) -> None:
        if player_input['accelerate']:
            car.accelerate()
        if player_input['reverse']:
            car.reverse()
        if player_input['brake']:
            car.brake()
        if player_input['left']:
            car.turn(1)       # +1 = left
        if player_input['right']:
            car.turn(-1)      # -1 = right

    def render(self) -> None:
        self.view.draw(self.model)

    def quit(self) -> None:
        self.running = False
        pygame.quit()
        sys.exit()

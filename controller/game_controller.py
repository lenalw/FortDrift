import pygame
import sys
from constants import (
    WINDOW_WIDTH, WINDOW_HEIGHT, FPS,
    GameState
)
from model.car import Car
from model.game_model import GameModel
from view.game_view import GameView
from controller.input_handler import InputHandler, PLAYER_1_KEYS, PLAYER_2_KEYS


class GameController:
    """Runs the game loop: reads the keys, updates the model and asks the view to draw it"""

    def __init__(self) -> None:
        """Creates the window, the model, the view and one input handler per player"""
        # the game is always drawn in WINDOW_WIDTH x WINDOW_HEIGHT, SCALED stretches it to the window size
        # (keeping the proportions) and RESIZABLE lets the player resize the window
        self.screen = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT), pygame.SCALED | pygame.RESIZABLE)
        self.clock = pygame.time.Clock()
        self.model = GameModel()
        self.view = GameView(self.screen)
        self.input_handlers = [InputHandler(PLAYER_1_KEYS), InputHandler(PLAYER_2_KEYS)]  # one per player, same order as model.cars
        self.running = True

    def run(self) -> None:
        """Repeats events -> update -> render at FPS frames per second until the game is closed"""
        while self.running:
            self.handle_events()
            self.update()
            self.render()
            self.clock.tick(FPS)

    def handle_events(self) -> None:
        """Handles the window closing and sends every key press to handle_keydown"""
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.quit()

            elif event.type == pygame.KEYDOWN:
                self.handle_keydown(event)

    def handle_keydown(self, event: pygame.event.Event) -> None:
        """Sends a key press to the handler of the current screen"""
        key = event.key
        state = self.model.state
        if state == GameState.MENU:
            self.handle_menu_key(key)

        elif state == GameState.THEME:
            self.handle_theme_key(key)

        elif state == GameState.CIRCUIT:
            self.handle_circuit_key(key)

        elif state == GameState.CAR:
            # the whole event, because typing a name needs the character (event.unicode)
            self.handle_car_key(event)

        elif state == GameState.RACING:
            self.handle_racing_key(key)

        elif state == GameState.PAUSED:
            self.handle_pause_key(key)

        elif state == GameState.FINISHED:
            self.handle_finished_key(key)

        elif state == GameState.RULES:
            self.handle_rules_key(key)

    def handle_racing_key(self, key: int) -> None:
        """During the race, Esc pauses it and asks the players if they really want to quit,
        Left Ctrl (player 1) and Right Ctrl (player 2) send the car back to its last checkpoint"""
        if key == pygame.K_ESCAPE:
            self.view.reset_quit_choice()
            # the model only moves the cars in RACING, so the race is frozen while PAUSED
            self.model.state = GameState.PAUSED
        elif key == pygame.K_LCTRL:
            self.model.respawn_player(0)  # player 1 goes back to its last checkpoint
        elif key == pygame.K_RCTRL:
            self.model.respawn_player(1)  # player 2 goes back to its last checkpoint

    def handle_pause_key(self, key: int) -> None:
        """Quit confirmation: Left/Right choose Yes or No, Enter confirms, Esc goes back to the race"""
        if key in (pygame.K_LEFT, pygame.K_RIGHT):
            self.view.toggle_quit_choice()
        elif key == pygame.K_ESCAPE:
            self.model.state = GameState.RACING
        elif key == pygame.K_RETURN:
            if self.view.quit_yes:
                # the next race starts with empty names and the first cars again
                self.model.reset_players()
                self.model.state = GameState.MENU
            else:
                self.model.state = GameState.RACING

    def handle_rules_key(self, key: int) -> None:
        """Rules window before the race: Enter starts the countdown, Esc goes back to the car menu"""
        if key == pygame.K_RETURN:
            self.model.start_countdown()
        elif key == pygame.K_ESCAPE:
            self.model.state = GameState.CAR

    def handle_finished_key(self, key: int) -> None:
        """End screen: Enter goes back to the main menu, for a new race with new players"""
        if key == pygame.K_RETURN:
            self.model.reset_players()
            self.model.state = GameState.MENU

    def handle_menu_key(self, key: int) -> None:
        """Main menu: Enter goes to the theme menu, Esc closes the game"""
        if key == pygame.K_RETURN:
            self.model.state = GameState.THEME
        elif key == pygame.K_ESCAPE:
            self.quit()

    def handle_theme_key(self, key: int) -> None:
        """Theme menu: Left/Right change the theme, Enter goes to the circuit menu, Esc goes back"""
        if key == pygame.K_LEFT:
            self.view.change_theme(-1)
        elif key == pygame.K_RIGHT:
            self.view.change_theme(1)

        elif key == pygame.K_ESCAPE:
            self.model.state = GameState.MENU

        elif key == pygame.K_RETURN:
            self.model.state = GameState.CIRCUIT

    def handle_circuit_key(self, key: int) -> None:
        """Circuit menu: Left/Right change the circuit, Up/Down the number of laps,
        Enter goes to the car menu, Esc goes back"""
        if key == pygame.K_LEFT:
            self.model.change_circuit(-1)
        elif key == pygame.K_RIGHT:
            self.model.change_circuit(1)

        elif key == pygame.K_UP:
            self.model.change_laps(1)
        elif key == pygame.K_DOWN:
            self.model.change_laps(-1)

        elif key == pygame.K_ESCAPE:
            self.model.state = GameState.THEME

        elif key == pygame.K_RETURN:
            self.view.reset_car_focus()
            self.model.state = GameState.CAR

    def handle_car_key(self, event: pygame.event.Event) -> None:
        """Car menu, step by step: name, type then color of Player 1, then the same for Player 2.
        Enter confirms the step (the last one starts the race), Esc goes back one step"""
        key = event.key
        #the view knows the current step and the model stores the choices
        player, row = self.view.get_focused_row()

        if key == pygame.K_RETURN:
            if not self.view.move_car_focus(1):
                self.start_race()

        elif key == pygame.K_ESCAPE:
            if not self.view.move_car_focus(-1):
                self.model.state = GameState.CIRCUIT

        elif row == "name":
            if key == pygame.K_BACKSPACE:
                self.model.players[player].remove_letter()
            else:
                self.model.players[player].add_letter(event.unicode)

        elif key in (pygame.K_LEFT, pygame.K_RIGHT):
            direction = -1 if key == pygame.K_LEFT else 1
            if row == "type":
                self.model.change_car_type(player, direction)
            elif row == "color":
                self.model.change_car_color(player, direction)

    def start_race(self) -> None:
        """Loads the chosen circuit with the chosen cars and starts the race"""
        for player in self.model.players:
            player.fix_empty_name()
        self.model.load_circuit(self.model.get_circuit_name())
        self.view.set_cars(self.model.cars)
        # the rules window comes first, then the countdown, then the race
        self.model.state = GameState.RULES

    def update(self) -> None:
        """During the race, applies the held keys of each player to their car, then updates the model"""
        if self.model.state == GameState.COUNTDOWN:
            self.model.update_countdown()   # the cars wait for the start
            return
        if self.model.state != GameState.RACING:
            return

        for player, (car, handler) in enumerate(zip(self.model.cars, self.input_handlers)):
            # the model removes the actions forbidden by special blocks (ex: no turning)
            player_input = self.model.filter_input(player, handler.get_inputs())
            self.apply_input(car, player_input)
        self.model.update()

    def apply_input(self, car: Car, player_input: dict) -> None:
        """Calls the Car method of each action pressed by the player (see InputHandler.get_inputs)"""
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
        """Asks the view to draw the current state of the model"""
        self.view.draw(self.model)

    def quit(self) -> None:
        """Stops the loop and closes the game"""
        self.running = False
        pygame.quit()
        sys.exit()
"""Model of the game: current screen, menu choices, circuit, cars and race"""

import math
from constants import (GameState, CIRCUITS_DIR, ASSETS_DIR, MIN_LAPS, MAX_LAPS, DEFAULT_LAPS, FPS, COUNTDOWN_SECONDS,
                       DROP_DISTANCE, BOMB_DELAY)
from model.car import Car, get_car_class
from model.circuit import Circuit
from model.race import Race
from model.terrain import get_terrain
from model.player import Player
from model.track_object import TrackObject, BananaPeel, Bomb, OilSlick
from model.item import behind

class GameModel:
    """Holds the state of the game: current screen, chosen circuit and the cars of the players"""

    def __init__(self):
        """Starts on the main menu, with no circuit loaded and no car yet"""
        self.state: str = GameState.MENU
        self.circuit: Circuit | None = None

        # one car per player, created when the race starts (see spawn_cars)
        self.cars: list[Car] = []
        # class chosen by each player in the car menu
        self.car_classes: list[type[Car]] = [Car, Car] #default

        # circuit file names without ".txt", sorted so the menu order never changes
        self.circuit_names: list[str] = sorted(path.stem for path in CIRCUITS_DIR.glob("*.txt"))
        self.circuit_index: int = 0
        #number of laps of the race, chosen in the circuit menu
        self.nb_laps: int = DEFAULT_LAPS

        self.car_catalogue = self.load_car_catalogue()
        self.players: list[Player] = [Player("Player 1"), Player("Player 2")]
        # created by load_circuit, holds laps, checkpoints and winner
        self.race: Race | None = None 
        #frames since the start of the race, only counted while RACING so the pause doesn't count
        self.race_frames: int = 0
        #for each player, the value of race_frames at the end of each of their laps (for the end screen)
        self.lap_end_frames: list[list[int]] = [[], []]
        # frames left before the start, during the 3, 2, 1
        self.countdown_frames: int = 0
        # True once the players went through (or skipped) the rules: they only see them before their first race
        self.rules_seen: bool = False
        # bananas and bombs dropped on the track by the items
        self.track_objects: list[TrackObject] = []

    def load_circuit(self, name: str = "classic") -> None:
        """Loads circuits/<name>.txt and places the cars on it"""
        self.circuit = Circuit.from_file(CIRCUITS_DIR / f"{name}.txt")
        self.spawn_cars()
        start_tiles = [self.circuit.get_tile_at_pixel(car.x, car.y) for car in self.cars]
        self.race = Race(self.circuit.nb_checkpoints, start_tiles, self.nb_laps)
        self.race_frames = 0
        self.lap_end_frames = [[], []]
        self.track_objects = []

    def load_car_catalogue(self) -> dict[str, list[str]]:
        """Reads the car types and their colors from assets/cars/<type>/<color>.png
        Returns a dict type -> sorted colors, ex: {"muscle": ["black", "red"], ...}"""
        res = {}

        for elem in sorted((ASSETS_DIR / "cars").iterdir()):
            # skip files lying directly in assets/cars (ex: red_car.png)
            if not elem.is_dir():
                continue
            colors = sorted(car.stem for car in elem.glob("*.png"))
            res[elem.name] = colors

        return res

    
    def spawn_cars(self) -> None:
        """Creates one car per player from its chosen class and design, on the start_<player number> tile
        (or on the top-left tile if the circuit has no start)"""
        self.cars = [] #reset

        for i, car_class in enumerate(self.car_classes):
            #player k starts on start_k; k =1,2
            start = self.circuit.find_block(f"start_{i + 1}")
            #car image chosen by this player in the car menu
            design = self.players[i].get_design(self.car_catalogue)
            # the car type decides the stats (ex: "supercar/red" -> Speedster)
            car_class = get_car_class(design)

            if start is None:
                self.cars.append(car_class(0, 0, design))
            else:
                self.cars.append(car_class(start.col, start.row, design))


    def reset_players(self) -> None:
        """Forgets the names and cars of every player, so the next car menu starts from zero"""
        for player in self.players:
            player.reset_choices()

    def change_laps(self, direction: int) -> None:
        """Adds (+1) or removes (-1) one lap, between MIN_LAPS and MAX_LAPS (no looping)"""
        new_laps = self.nb_laps + direction
        if MIN_LAPS <= new_laps <= MAX_LAPS:
            self.nb_laps = new_laps

    def change_car_type(self, player_index: int, direction: int) -> None:
        """Changes the car type chosen by a player: +1 for the next one, -1 for the previous one"""
        self.players[player_index].change_type(direction, self.car_catalogue)

    def change_car_color(self, player_index: int, direction: int) -> None:
        """Changes the car color chosen by a player: +1 for the next one, -1 for the previous one"""
        self.players[player_index].change_color(direction, self.car_catalogue)


    def update(self) -> None:
        """Moves every car according to the terrain under it, then applies the void
        and the blocks of its new tile. Only during the race"""
        if self.state != GameState.RACING or self.circuit is None:
            return
        self.race_frames += 1

        for player, car in enumerate(self.cars):
            car.update(self.get_terrain_at)

            # after moving: the car may now be in the void or on a block
            terrain = self.get_terrain_at(car.x, car.y)
            if terrain.respawns_car:
                car.take_damage(terrain.fall_damage)   # the water costs a heart, the void nothing
                self.race.respawn(player, car)
            else:
                tile = self.circuit.get_tile_at_pixel(car.x, car.y)
                self.race.enter_tile(player, car, tile)

            # the race has one more lap than we saved: this lap just ended, keep its time
            if self.race.laps[player] > len(self.lap_end_frames[player]):
                self.lap_end_frames[player].append(self.race_frames)
        
        
        self.update_items()
        
        #car-to-car collision, once both cars have moved
        if len(self.cars) == 2:
            self.cars[0].collide_with(self.cars[1], self.get_terrain_at)

        if self.race.is_finished():
            self.state = GameState.FINISHED


    def start_countdown(self) -> None:
        """Starts the 3, 2, 1 before the race (after the rules window)."""
        self.countdown_frames = COUNTDOWN_SECONDS * FPS
        self.state = GameState.COUNTDOWN

    def update_countdown(self) -> None:
        """Counts down one frame, the race starts when it reaches 0."""
        self.countdown_frames -= 1
        if self.countdown_frames <= 0:
            self.state = GameState.RACING

    def get_countdown_number(self) -> int:
        """Number to show during the countdown: 3, then 2, then 1."""
        return math.ceil(self.countdown_frames / FPS)
    def update_items(self) -> None:
        """Counts down the stars and updates the bananas and bombs, removing the finished ones."""
        for car in self.cars:
            if car.invincible_frames > 0:
                car.invincible_frames -= 1
        for track_object in self.track_objects:
            track_object.update(self.cars)
        self.track_objects = [obj for obj in self.track_objects if not obj.is_done]

    def use_item(self, player: int) -> None:
        """Uses the item held by the player, when they press their item key."""
        if self.state != GameState.RACING or self.race is None:
            return
        item = self.race.take_item(player)
        if item is not None:
            item.use(player, self)
    
    
    def drop_trap(self, player: int, trap: str) -> None:
        """Drops a trap ("banana", "bomb" or "oil") behind the car of the player, if they have traps left."""
        if self.state != GameState.RACING or self.race is None:
            return
        if not self.race.use_trap(player):
            return  # no trap left for this race
        x, y = behind(self.cars[player], DROP_DISTANCE)
        if trap == "banana":
            self.track_objects.append(BananaPeel(x, y))
        elif trap == "bomb":
            self.track_objects.append(Bomb(x, y, BOMB_DELAY))
        else:
            self.track_objects.append(OilSlick(x, y))
   
   
    def filter_input(self, player: int, player_input: dict) -> dict:
        """Returns the input of a player without the actions forbidden by special blocks."""
        if self.race is None:
            return player_input
        return {action: pressed and not self.race.is_blocked(player, action)
                for action, pressed in player_input.items()}
    
    
    def respawn_player(self, player: int) -> None:
        """Sends a player back to its last checkpoint, when they press their respawn key."""
        if self.state == GameState.RACING and self.race is not None:
            self.race.respawn(player, self.cars[player])
    
    
    def get_terrain_at(self, x: float, y: float):
        """Returns the Terrain under a pixel position. Outside the map counts as void."""
        tile = self.circuit.get_tile_at_pixel(x, y)
        terrain_name = tile.terrain if tile else "void"
        return get_terrain(terrain_name)

    def change_circuit(self, direction: int) -> None:
        """Selects the next (+1) or previous (-1) circuit, looping at the ends"""
        self.circuit_index = (self.circuit_index + direction) % len(self.circuit_names)

    def get_circuit_name(self) -> str:
        """Returns the name of the selected circuit (file name without ".txt")"""
        return self.circuit_names[self.circuit_index]

    def get_circuits(self) -> list[str]:
        """Returns the names of every circuit found in circuits/"""
        return self.circuit_names
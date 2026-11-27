from constants import GameState, CIRCUITS_DIR
from model.car import Car
from model.circuit import Circuit
from model.terrain import get_terrain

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


    def load_circuit(self, name: str = "test_track") -> None:
        """Loads circuits/<name>.txt and places the cars on it"""
        self.circuit = Circuit.from_file(CIRCUITS_DIR / f"{name}.txt")
        self.spawn_cars()


    def spawn_cars(self) -> None:
        """Creates one car per player from its chosen class, on the start_<player number> tile
        (or on the top-left tile if the circuit has no start)"""
        self.cars = [] #reset

        for i, car_class in enumerate(self.car_classes):
            #player k starts on start_k; k =1,2
            start = self.circuit.find_block(f"start_{i + 1}")

            if start is None:
                self.cars.append(car_class(0, 0))
            else:
                self.cars.append(car_class(start.col, start.row))

    def update(self) -> None:
        """Moves every car according to the terrain under it, only during the race"""
        if self.state != GameState.RACING or self.circuit is None:
            return
        for car in self.cars:
            tile = self.circuit.get_tile_at_pixel(car.x, car.y)
            terrain_name = tile.terrain if tile else "void"
            car.update(get_terrain(terrain_name))

    def change_circuit(self, direction):
        self.circuit_index = (self.circuit_index + direction) % len(self.circuit_names)
        self.circuit = self.circuit_names[self.circuit_index]

    def get_circuit_name(self):
        return self.circuit_names[self.circuit_index]

    def get_circuits(self) : 
        return self.circuit_names
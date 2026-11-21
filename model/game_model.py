from constants import GameState, CIRCUITS_DIR
from model.car import Car
from model.circuit import Circuit


class GameModel:

    def __init__(self):
        self.state: str = GameState.MENU
        self.circuit: Circuit | None = None
        self.car: Car | None = None

    def load_circuit(self, name: str = "test_track") -> None:
        """Loads circuits/<name>.txt and places the car on it"""
        self.circuit = Circuit.from_file(CIRCUITS_DIR / f"{name}.txt")
        self.spawn_car()

    def spawn_car(self) -> None:
        """Places the car on the start tile (or top-left tile if there is none)"""
        start = self.circuit.find_block("start_1")
        if start is None:
            self.car = Car(0, 0)
        else:
            self.car = Car(start.col, start.row)

    def update(self) -> None:
        if self.state != GameState.RACING or self.circuit is None:
            return
        self.car.update_position()

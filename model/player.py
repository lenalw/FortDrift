class Player:
    """A player of the race: their name and the car they chose in the car menu"""

    def __init__(self, name: str):
        """Creates a player with the given name and the first car of the catalogue"""
        self.name: str = name
        #indexes in the car catalogue, changed by the car menu
        self.type_index: int = 0
        self.color_index: int = 0

    def get_design(self, catalogue: dict[str, list[str]]) -> str:
        """Returns the name of the chosen car image, ex: "muscle/red" """
        
        car_type = list(catalogue)[self.type_index]
        color = catalogue[car_type][self.color_index]
        return f"{car_type}/{color}"

    def change_type(self, direction: int, catalogue: dict[str, list[str]]) -> None:
        """Goes to the next (+1) or previous (-1) car type, looping at the ends"""
        self.type_index = (self.type_index + direction) % len(catalogue)
        # the new type may have fewer colors, so start again from its first one
        self.color_index = 0

    def change_color(self, direction: int, catalogue: dict[str, list[str]]) -> None:
        """Goes to the next (+1) or previous (-1) color of the current type, looping at the ends"""
        car_type = list(catalogue)[self.type_index]
        self.color_index = (self.color_index + direction) % len(catalogue[car_type])

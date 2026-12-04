"""Menu choices of one player: name, car type and color"""

from constants import MAX_NAME_LENGTH


class Player:
    """A player of the race: their name and the car they chose in the car menu"""

    def __init__(self, name: str):
        """Creates a player with the first car of the catalogue and no name typed yet.
        name is the default name, used if the player does not type one"""
        # never changed, used if the player leaves their name empty
        self.default_name: str = name
        self.reset_choices()

    def reset_choices(self) -> None:
        """Forgets the name and the car chosen in the car menu, used when a race is left"""
        self.name: str = ""
        #indexes in the car catalogue, changed by the car menu
        self.type_index: int = 0
        self.color_index: int = 0

    def get_design(self, catalogue: dict[str, list[str]]) -> str:
        """Returns the name of the chosen car image, ex: "muscle/red" """
        
        car_type = list(catalogue)[self.type_index]
        color = catalogue[car_type][self.color_index]
        return f"{car_type}/{color}"

    def add_letter(self, letter: str) -> None:
        """Adds one letter at the end of the name.
        Does nothing if the name is already full, or if the key is not a visible character"""
        if letter.isprintable() and len(self.name) < MAX_NAME_LENGTH:
            self.name += letter

    def remove_letter(self) -> None:
        """Removes the last character of the name (Backspace)"""
        self.name = self.name[:-1]

    def fix_empty_name(self) -> None:
        """Gives back the default name if the player left their name empty"""
        if self.name == "":
            self.name = self.default_name
    
    def change_type(self, direction: int, catalogue: dict[str, list[str]]) -> None:
        """Goes to the next (+1) or previous (-1) car type, looping at the ends"""
        self.type_index = (self.type_index + direction) % len(catalogue)
        # the new type may have fewer colors, so start again from its first one
        self.color_index = 0

    def change_color(self, direction: int, catalogue: dict[str, list[str]]) -> None:
        """Goes to the next (+1) or previous (-1) color of the current type, looping at the ends"""
        car_type = list(catalogue)[self.type_index]
        self.color_index = (self.color_index + direction) % len(catalogue[car_type])

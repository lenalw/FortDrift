"""Terrains and their physics values (road, grass, dirt, ice, void, water, wall, tree)"""

from abc import ABC, abstractmethod
from constants import WATER_DAMAGE

class Terrain(ABC):
    """
    - traction: how well the car accelerates and brakes (1.0 = perfect grip).
    - drift_threshold: sideways speed needed before the car starts drifting.
      Low value = easier drift
    - drift_friction: Low value = the car slides for a long time.
    - ground_friction: fraction of speed kept each frame (lower = the ground slows the car more).
    - respawns_car: True if a car on this terrain must go back to its last checkpoint.
    - is_solid: True if cars can't drive into this terrain and bounce off it instead.
    - fall_damage: HP lost by a car that falls in this terrain (only used if respawns_car).
    """

    # most terrains just change the physics, only Void (and Water) send the car back
    respawns_car = False
    fall_damage = 0.0
    # most terrains can be driven on, only walls (and trees) block the car
    is_solid = False

    def __init__(self, traction: float, drift_threshold: float,
                 drift_friction: float, ground_friction: float):
        """Stores the physics values of the terrain (see the list above)"""
        self.traction = traction
        self.drift_threshold = drift_threshold
        self.drift_friction = drift_friction
        self.ground_friction = ground_friction

    @abstractmethod
    def get_name(self) -> str:
         """Returns the terrain name used in the circuit files (see LETTER_TO_TERRAIN)."""
       




class Road(Terrain):
    """Asphalt: high traction, hard drift, stops sliding quickly"""

    def __init__(self):
        """Sets the road physics values"""
        super().__init__(traction=1.0, drift_threshold=0.15, 
                         drift_friction=0.25, ground_friction=0.99) #grass should be slippery

    def get_name(self) -> str:
        """Returns "road" (its name in the circuit files)"""
        return "road"

class Grass(Terrain):
    """Grass: medium traction, easy drift, high friction when drifting"""

    def __init__(self):
        """Sets the grass physics values"""
        super().__init__(traction=0.6, drift_threshold=0.08,
                         drift_friction=0.15, ground_friction=0.985)

    def get_name(self) -> str:
        """Returns "grass" (its name in the circuit files)"""
        return "grass"


class Dirt(Terrain):
    """Dirt: medium traction, easy drift, medium friction"""

    def __init__(self):
        """Sets the dirt physics values"""
        super().__init__(traction=0.6, drift_threshold=0.1,
                         drift_friction=0.08, ground_friction=0.99)

    def get_name(self) -> str:
        """Returns "dirt" (its name in the circuit files)"""
        return "dirt"


class Ice(Terrain):
    """Ice: low traction, almost always drifting, almost no friction"""

    def __init__(self):
        """Sets the ice physics values"""
        super().__init__(traction=0.35, drift_threshold=0.02,
                         drift_friction=0.02, ground_friction=0.995)

    def get_name(self) -> str:
        """Returns "ice" (its name in the circuit files)"""
        return "ice"


class Void(Terrain):
    """Void: the car falls, it goes back to its last checkpoint with no speed"""

    respawns_car = True

    def __init__(self):
        """Sets empty physics values, they are never used"""
        # the physics values are never really used: the car is teleported right away
        super().__init__(traction=0.0, drift_threshold=0.0,
                         drift_friction=0.0, ground_friction=0.0)

    def get_name(self) -> str:
        """Returns "void" (its name in the circuit files)"""
        return "void"


class Water(Void):
    """Water: like the void, but the car also loses a heart when it falls in"""

    fall_damage = WATER_DAMAGE

    def get_name(self) -> str:
        """Returns "water" (its name in the circuit files)"""
        return "water"


class Wall(Terrain):
    """Wall: solid, the car can't drive into it and bounces off"""

    is_solid = True

    def __init__(self):
        """Sets empty physics values, they are never used"""
        # the physics values are never used: the car never stands on a wall
        super().__init__(traction=0.0, drift_threshold=0.0,
                         drift_friction=0.0, ground_friction=0.0)

    def get_name(self) -> str:
        """Returns "wall" (its name in the circuit files)"""
        return "wall"


class Tree(Wall):
    """Tree: behaves exactly like a wall, only its name (and so its look) changes"""

    def get_name(self) -> str:
        """Returns "tree" (its name in the circuit files)"""
        return "tree"
    
TERRAINS = {"road": Road(), "grass": Grass(), "dirt": Dirt(), "ice": Ice(), "void": Void(), "water": Water(), "wall": Wall(), "tree": Tree()}

def get_terrain(name: str) -> Terrain:
    """Returns the Terrain object for a tile's terrain name (road if it has no physics yet)."""
    return TERRAINS.get(name, TERRAINS["road"])
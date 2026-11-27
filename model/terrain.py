from abc import ABC, abstractmethod 

class Terrain(ABC):
    """
    - traction: how well the car accelerates and brakes (1.0 = perfect grip).
    - drift_threshold: sideways speed needed before the car starts drifting.
      Low value = easier drift
    - drift_friction: Low value = the car slides for a long time.
    - ground_friction: fraction of speed kept each frame (lower = the ground slows the car more).
    """

    def __init__(self, traction: float, drift_threshold: float,
                 drift_friction: float, ground_friction: float):
        self.traction = traction
        self.drift_threshold = drift_threshold
        self.drift_friction = drift_friction
        self.ground_friction = ground_friction

    @abstractmethod
    def get_name(self) -> str:
         """Returns the terrain name used in the circuit files (see LETTER_TO_TERRAIN)."""
       




class Road(Terrain): # Asphalt: high traction, hard drift, stops sliding quickly

    def __init__(self):
        super().__init__(traction=1.0, drift_threshold=0.3,
                         drift_friction=0.25, ground_friction=0.99)

    def get_name(self) -> str:
        return "road"

class Grass(Terrain):# Grass: medium traction, easy drift, high friction when drifting

    def __init__(self):
        super().__init__(traction=0.6, drift_threshold=0.2,
                         drift_friction=0.15, ground_friction=0.985)

    def get_name(self) -> str:
        return "grass"


class Dirt(Terrain): # Dirt: medium traction, easy drift, medium friction

    def __init__(self):
        super().__init__(traction=0.6, drift_threshold=0.1,
                         drift_friction=0.08, ground_friction=0.99)

    def get_name(self) -> str:
        return "dirt"


class Ice(Terrain): # Ice: low traction, almost always drifting, almost no friction

    def __init__(self):
        super().__init__(traction=0.35, drift_threshold=0.02,
                         drift_friction=0.02, ground_friction=0.995)

    def get_name(self) -> str:
        return "ice"


TERRAINS = {"road": Road(), "grass": Grass(), "dirt": Dirt(), "ice": Ice()}

def get_terrain(name: str) -> Terrain:
    """Returns the Terrain object for a tile's terrain name (road if it has no physics yet)."""
    return TERRAINS.get(name, TERRAINS["road"])
from pathlib import Path
ASSETS_DIR = Path(__file__).parent / "assets"
CIRCUITS_DIR = Path(__file__).parent / "circuits"
FONT_PATH = ASSETS_DIR / "fonts" / "Jersey10-Regular.ttf"

WINDOW_WIDTH = 1024
WINDOW_HEIGHT = 768
FPS = 60

TILE_SIZE = 64
GRID_COLS = 16
GRID_ROWS = 12

CAR_ACCELERATION = 0.05
CAR_REVERSE_ACCELERATION = 0.03   # gas in R is weaker than in D
CAR_SHIFT_MAX_SPEED = 0.1         # gear can only change below this speed
CAR_WIDTH = 30
CAR_HEIGHT = 50
CAR_BRAKE = 0.1
CAR_MAX_SPEED = 6.0
CAR_MAX_REVERSE = 2.0
CAR_TURN_SPEED = 3.0   # degrees per frame
CAR_FRICTION = 0.99

class GameState:
    MENU = "menu"
    RACING = "racing"
    THEME = "theme"
    CIRCUIT = "circuit"
    CAR = "car"
    FINISHED = "finished"


# --- Couleurs UI ---
COLOR_BG = (15, 15, 25)
COLOR_TEXT = (240, 240, 240)
COLOR_ACCENT = (255, 200, 0)
COLOR_PANEL = (30, 30, 50)
COLOR_PANEL_BORDER = (60, 60, 100)


# --- Colors terrain ---
TERRAIN_TYPES = {"road": (80, 80, 90), "grass": (60, 140, 60), "dirt": (120, 85, 50), "ice": (185, 225, 245), "void": (0, 0, 0), "wall": (40, 40, 40), "tree" : (60, 200, 60), "water" : (40, 40, 140)}


# --- terrain letters ---
LETTER_TO_TERRAIN = {"R": "road", "G": "grass", "D": "dirt", "I": "ice", "V": "void", "W": "wall", "T": "tree", "~": "water"}

LETTER_TO_BLOCK = {"C": "checkpoint", "F": "finish", "B": "boost", "1": "start_1", "2": "start_2"}


# --- Colors blocks (used when there is no image in assets/blocks/) ---
BLOCK_COLORS = {
    "checkpoint": (0, 180, 255, 90), #4th value = transparency (0-255)
    "boost": (255, 140, 0),
    "finish_light": (240, 240, 240),
    "finish_dark": (20, 20, 20),
    "start": (240, 240, 240),
}
FINISH_SQUARES = 4 #the finish tile is a 4x4 checkerboard ~~ for now
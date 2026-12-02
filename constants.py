from pathlib import Path
ASSETS_DIR = Path(__file__).parent / "assets"
CIRCUITS_DIR = Path(__file__).parent / "circuits"
FONT_PATH = ASSETS_DIR / "fonts" / "Jersey10-Regular.ttf"

FPS = 60

TILE_SIZE = 64
GRID_COLS = 16
GRID_ROWS = 12

HUD_HEIGHT = 80 #band above the circuit during the race (names, laps, speed)
WINDOW_WIDTH = 1024
# the circuit (12 rows of 64 px) plus the HUD band, so the HUD never hides the track
WINDOW_HEIGHT = GRID_ROWS * TILE_SIZE + HUD_HEIGHT

CAR_ACCELERATION = 0.05
CAR_REVERSE_ACCELERATION = 0.03   # reversing is weaker than going forward
CAR_WIDTH = 30
CAR_HEIGHT = 50
CAR_BRAKE = 0.1
CAR_MAX_SPEED = 6.0
CAR_MAX_REVERSE = 2.0
CAR_TURN_SPEED = 3.0   # degrees per frame
CAR_FRICTION = 0.99
CAR_COLLISION_RADIUS = 15   # pixels from the car's center to its edge, for collisions
WALL_BOUNCE = 0.4           # fraction of speed kept (reversed) when the car hits a wall
CAR_AIR_DRAG = 0.0005   # air friction: the faster the car goes, the more speed the air takes away
CARS_BOUNCE = 0.8            # bounciness of a car-to-car hit (0 = the cars stick together, 1 = perfect bounce)
HANDBRAKE_GRIP = 0.5   # fraction of the grip limit kept while braking
MIN_TURN_SPEED = 0.05    # below this speed the car can't turn (it is basically stopped)
FULL_TURN_SPEED = 1.0    # from this speed the steering works at full strength

class GameState:
    MENU = "menu"
    RACING = "racing"
    THEME = "theme"
    CIRCUIT = "circuit"
    CAR = "car"
    FINISHED = "finished"
    PAUSED = "paused" #race stopped by Esc, waiting for the "quit the race?" answer


# --- Couleurs UI ---
COLOR_BG = (20, 12, 36)
COLOR_TEXT = (245, 235, 255)
COLOR_ACCENT = (0, 230, 255)
COLOR_PANEL = (40, 24, 64)
COLOR_PANEL_BORDER = (255, 60, 170)
COLOR_HINT = (170, 150, 200) # softer than the text so the hints don't draw attention

FONT_SIZE = 30
HINT_FONT_SIZE = 24
BIG_FONT_SIZE = 64 #title of the end screen
MAX_NAME_LENGTH = 10 #for the name to fit on the car menu and the HUD

# number of laps chosen in the circuit menu
MIN_LAPS = 1
MAX_LAPS = 5
DEFAULT_LAPS = 3

# size of the circuit preview in the circuit menu (4:3 like the window)
PREVIEW_WIDTH = 360
PREVIEW_HEIGHT = 270
# height of the car image in the car menu
CAR_PREVIEW_HEIGHT = 160

# --- HUD ---
HUD_MARGIN = 6 # space between the edges of the band and the player panels
ICON_HEIGHT = 52 # height of the small car image of each player
SPEED_TO_KMH = 40 # display scale: pixels per frame -> "km/h" shown to the player
SPEED_BAR_WIDTH = 80 # width of the speed bar, full at CAR_MAX_SPEED
COMPASS_RADIUS = 20 # size of the compass showing heading and real direction
COLOR_DRIFT = (255, 60, 170) # color of the DRIFT bar
FLASH_MS = 120 # how fast the DRIFT bar blinks, in milliseconds
SMALL_ICON_SIZE = 24 # flags and lap icon: 16 px pixel art images shown a bit bigger
ICON_GAP = 4 # pixels between two checkpoint flags
CHECKPOINT_AREA = 100 # width available for the flags, before the compass
FLAG_WAVE_MS = 300 # time between the two images of a waving flag, in milliseconds

# --- end screen ---
FINISH_FLAG_SIZE = 64 # waving flags on each side of the title (16 px images x 4)
TIMER_WIDTH = 100 # width of the middle of the band, between the 2 player panels, for the race time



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
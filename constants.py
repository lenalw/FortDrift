"""Every setting of the game in one place: window, physics, colors, circuits, HUD, sounds"""

from pathlib import Path
ASSETS_DIR = Path(__file__).parent / "assets"
CIRCUITS_DIR = Path(__file__).parent / "circuits"
FONT_PATH = ASSETS_DIR / "fonts" / "Jersey10-Regular.ttf"

FPS = 60
COUNTDOWN_SECONDS = 3   # length of the 3, 2, 1 before the race
GO_SECONDS = 0.8        # how long "GO!" stays on screen once the race started

# --- race sounds ---
SKID_MIN_FRAMES = 6 # a drift must last this many frames before the skid sound starts (no click on tiny slides)
SKID_FADE_MS = 150 # the skid sound fades out instead of stopping at once
IMPACT_COOLDOWN = FPS // 3 # frames between two impact sounds of the same car, so rubbing a wall plays it only once

TILE_SIZE = 64
GRID_COLS = 16
GRID_ROWS = 12

HUD_HEIGHT = 100 #band above the circuit during the race (names, laps, speed)
WINDOW_WIDTH = 1024
# the circuit (12 rows of 64 px) plus the HUD band, so the HUD never hides the track
WINDOW_HEIGHT = GRID_ROWS * TILE_SIZE + HUD_HEIGHT
WINDOW_MARGIN = 100  # pixels left free around the window on a small screen (title bar, taskbar)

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

# car health
MAX_HEALTH = 100          # health of a new car
MIN_SPEED_FACTOR = 0.5    # at 0 HP the car keeps half of its top speed, so it can still finish
WALL_DAMAGE = 4           # HP lost per unit of speed above MIN_HIT_SPEED when hitting a wall
MIN_HIT_SPEED = 1.0       # slower hits (scraping along a wall) do no damage
CAR_HIT_DAMAGE = 3        # HP lost per unit of impulse when two cars hit each other
WATER_DAMAGE = 20         # HP lost when falling in the water: one heart of the HUD (5 hearts for 100 HP)
class GameState:
    """Names of the screens of the game, model.state is one of them"""
    MENU = "menu"
    RACING = "racing"
    THEME = "theme"
    CIRCUIT = "circuit"
    CAR = "car"
    FINISHED = "finished"
    PAUSED = "paused" #race stopped by Esc, waiting for the "quit the race?" answer
    RULES = "rules"          # rules and controls window, shown before each race
    COUNTDOWN = "countdown"  # 3, 2, 1 before the start, the cars can not move yet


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
COUNTDOWN_FONT_SIZE = 180 # 3, 2, 1 and GO! in the middle of the screen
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
SPEED_BAR_WIDTH = 50 # width of the speed and grip bars (the speed bar is full at CAR_MAX_SPEED)
HUD_LABEL_WIDTH = 52 # room for the SPEED / GRIP labels, the bars start after it
COMPASS_RADIUS = 16 # size of the compass showing heading and real direction
COLOR_DRIFT = (255, 60, 170) # color of the DRIFT bar
FLASH_MS = 120 # how fast the DRIFT bar blinks, in milliseconds
SMALL_ICON_SIZE = 24 # flags and lap icon: 16 px pixel art images shown a bit bigger
ICON_GAP = 4 # pixels between two checkpoint flags
HUD_FLAG_SIZE = 20 # checkpoint flags of the HUD, a bit smaller than the lap icon so they fit above the border
HEART_GAP = 1 # pixels between two hearts of the HUD
CHECKPOINT_AREA = 102 # width available for the flags, under the speed and grip bars
FLAG_WAVE_MS = 300 # time between the two images of a waving flag, in milliseconds
NB_HEARTS = 5 # the HP are shown as hearts: MAX_HEALTH / NB_HEARTS HP per heart
HEART_SIZE = 24 # 16 px pixel art heart shown a bit bigger
ITEM_ICON_SIZE = 28 # image of the item held by the player, in the HUD
# --- end screen ---
FINISH_FLAG_SIZE = 64 # waving flags on each side of the title (16 px images x 4)
TIMER_WIDTH = 100 # width of the middle of the band, between the 2 player panels, for the race time


# --- items ---
# chance of each rarity: an item is drawn with a weight, so a weight 10 item comes out 10 times more than a weight 1 item
RARITY_WEIGHTS = {"common": 10, "rare": 5, "epic": 2, "legendary": 1}
STAR_DURATION = 10 * FPS     # frames of invulnerability given by the star (10 seconds)
BANANA_SPEED_KEPT = 0.3      # fraction of the speed kept by a car that drives on a banana
BOMB_DELAY = 2 * FPS         # frames before a dropped bomb explodes
SHELL_BOMB_DELAY = FPS // 2  # the bomb of the blue shell explodes faster, right on the opponent
BOMB_RADIUS = 2 * TILE_SIZE  # cars closer than this to the bomb are stopped by the explosion
BOMB_DAMAGE = 30             # HP lost by a car caught in the explosion
EXPLOSION_DURATION = FPS // 2  # frames during which the explosion is drawn
TRAP_RADIUS = 20             # a car closer than this to a banana drives on it
DROP_DISTANCE = 40           # banana and bomb are dropped this far behind the car
TRACK_OBJECT_SIZE = 32       # size of a banana or a bomb drawn on the track
STAR_BLINK_MS = 100          # the golden circle of the star blinks every STAR_BLINK_MS
MAX_TRAPS = 3                # traps (banana, bomb, oil) each player can drop during a race
OIL_SLIDE = 0.5              # sideways speed given by an oil slick, as a fraction of the forward speed

# --- Colors terrain ---
TERRAIN_TYPES = {"road": (80, 80, 90), "grass": (60, 140, 60), "dirt": (120, 85, 50), "ice": (185, 225, 245), "void": (0, 0, 0), "wall": (40, 40, 40), "tree" : (60, 200, 60), "water" : (40, 40, 140)}


# --- Images of each theme ---
# each theme has its own folders: assets/tiles/<theme>/ for the ground, assets/decor/<theme>/ for the objects
# ground: theme folder -> terrain -> image names in tiles/<theme>/, each tile of this terrain gets one of them
# an image written several times comes out more often (ex: plain grass more often than flowers)
# a terrain with no image (empty list) is drawn with its color of TERRAIN_TYPES
ASPHALT = ["asphalt_1", "asphalt_1", "asphalt_2", "asphalt_3"]
GRASS = ["grass_1", "grass_2", "grass_3"]
SAND = ["sand_1", "sand_2"]
ICE = ["ice", "ice", "ice_cracked"]
WATER = [] #no image: plain dark blue square (color of TERRAIN_TYPES)

THEME_TILES = {
    "forest": {
        "road": ASPHALT,
        "grass": GRASS + GRASS + ["grass_flowers_1", "grass_flowers_2", "grass_tall"],
        "dirt": SAND,
        "ice": ICE,
        "void": [], #no image: black square, a hole where the car falls
        "water": WATER,
        "wall": GRASS, #ground under the trees of THEME_OBJECTS
        "tree": GRASS,
    },
    "city": {
        "road": ASPHALT + ["manhole"],
        "grass": GRASS,
        "dirt": SAND,
        "ice": ICE,
        "void": [], #no image: black square, a hole where the car falls
        "water": WATER,
        # W = roofs, the big buildings of CITY_BUILDINGS are put on top by CityTheme
        "wall": ["roof_gray", "roof_gray", "roof_gray", "roof_gray", "roof_red"],
        "tree": GRASS, #T = park
    },
    "desert": {
        "road": ASPHALT,
        "grass": SAND,
        "dirt": ["dirt"],
        "ice": ICE,
        "void": [], #no image: black square, a hole where the car falls
        "water": WATER,
        "wall": SAND, #ground under the cactus and palms of THEME_OBJECTS
        "tree": SAND,
    },
}

# objects (transparent background) drawn over the ground: theme folder -> terrain -> image names in decor/<theme>/
# each tile of this terrain gets one of them, at a random place inside the tile (None = no object on this tile)
# the first name must be a real object: it is the one shown in the theme menu
# only on solid terrains (W, T) so the player never drives "through" a tree or a rock
THEME_OBJECTS = {
    "forest": {
        #W (edge of the map): about 1 tile out of 2 gets a tree, so the forest is not a wall of trees
        "wall": ["tree_dark_48", "tree_48", "tree_big_60", "tree_dark_48", None, None, None, None],
        #T (next to the track): always an object (no None), else it looks like the grass we can drive on
        "tree": ["bush", "bush_flowers", "tree_48", "bush", "bush_flowers", "rock"],
    },
    "city": {
        "tree": ["tree_48", "tree_48", "tree_48", "bush", "bush_flowers", "bush_flowers", "lamp_post", "bench_h"],
    },
    "desert": {
        #a desert is mostly sand: about 1 tile out of 6 gets a cactus or a palm
        "wall": ["cactus_saguaro", "palm_tree", None, None, None, None, None, None, None, None, None, None],
        #T (next to the track): always an object, else it looks like the sand we can drive on
        "tree": ["cactus_barrel_cluster", "cactus_small", "palm_tree_small", "cactus_small"],
    },
}
PIXEL_SCALE = TILE_SIZE // 32 #the images are drawn for 32 px tiles, so x2 with our 64 px tiles

# multi-tile buildings of the city theme: image name in decor/city/ -> (width, height) in tiles
CITY_BUILDINGS = {
    "building_flat_3x3": (3, 3),
    "house_gray_3x2": (3, 2),
    "house_red_2x2": (2, 2),
    "house_brown_2x2": (2, 2),
    "building_flat_2x2": (2, 2),
}
CITY_BUILDING_GROUND = "sidewalk_1" #in tiles/city/, drawn under a building so its shadow falls on the sidewalk


# --- terrain letters ---
LETTER_TO_TERRAIN = {"R": "road", "G": "grass", "D": "dirt", "I": "ice", "V": "void", "W": "wall", "T": "tree", "~": "water"}

LETTER_TO_BLOCK = {"C": "checkpoint", "F": "finish", "B": "boost", "1": "start_1", "2": "start_2",
                   "S": "steering_lock", "K": "brake_lock", "E": "engine_off", "X": "reset",
                   "O": "barrel", "L": "oil", "H": "repair", "?": "item"}
# --- Colors blocks (used when there is no image in assets/blocks/) ---
BLOCK_COLORS = {
    "checkpoint": (240, 240, 240), #dashed line across the road
    "boost": (255, 140, 0),
    "finish_light": (240, 240, 240),
    "finish_dark": (20, 20, 20),
    "start": (240, 240, 240),
}
FINISH_SQUARES = 4 #the finish tile is a 4x4 checkerboard
DASH_LENGTH = 8 #length of one dash of the checkpoint line (the gap after it has the same length)
CHECKPOINT_LINE_WIDTH = 4
CHECKPOINT_FLAG_SIZE = 24 #the flag images are 16 px pixel art, a bit bigger than that
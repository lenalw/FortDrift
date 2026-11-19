from pathlib import Path
ASSETS_DIR = Path(__file__).parent / "assets"

WINDOW_WIDTH = 1024
WINDOW_HEIGHT = 768
FPS = 60

TILE_SIZE = 64
GRID_COLS = 16
GRID_ROWS = 12

CAR_ACCELERATION = 0.05
CAR_WIDTH = 30
CAR_HEIGHT = 50


class GameState:
    MENU = "menu"
    RACING = "racing"


# --- Couleurs UI ---
COLOR_BG = (15, 15, 25)
COLOR_TEXT = (240, 240, 240)
COLOR_ACCENT = (255, 200, 0)
COLOR_PANEL = (30, 30, 50)
COLOR_PANEL_BORDER = (60, 60, 100)


# --- Colors terrain ---
TERRAIN_COLORS = {"road": (80, 80, 90), "grass": (60, 140, 60), "dirt": (120, 85, 50), "void": (0, 0, 0), "wall": (40, 40, 40)}
import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
SETTINGS_FILE = os.path.join(BASE_DIR, "settings.json")

DB_CONFIG = {
    "dbname": "snake_db",
    "user": "postgres",
    "password": "Bakosh120108",
    "host": "localhost",
    "port": 5432,
}

WIDTH = 600
HEIGHT = 640
HUD_HEIGHT = 40
CELL_SIZE = 20

BLACK = (18, 18, 18)
WHITE = (255, 255, 255)
GRAY = (127, 140, 141)
DARK_GRAY = (38, 38, 42)
HUD_BG = (30, 39, 46)
PANEL_BG = (42, 50, 62)
BTN_BG = (60, 72, 90)
BTN_HOVER = (85, 100, 125)
ACCENT = (241, 196, 15)
OBSTACLE_COLOR = (149, 165, 166)
POISON_COLOR = (150, 0, 24)

FOOD_COLORS = {
    1: (231, 76, 60),
    2: (243, 156, 18),
    3: (241, 196, 15),
}

POWERUP_COLORS = {
    "Speed": (0, 210, 255),
    "Slow": (155, 89, 182),
    "Shield": (46, 204, 113),
}

FOODS_PER_LEVEL = 4
INITIAL_SPEED = 8
SPEED_STEP = 2
FOOD_LIFETIME = 5000
POWERUP_SPAWN_LIFETIME = 8000
POWERUP_EFFECT_DURATION = 5000
from pathlib import Path

BASE_DIR = Path(__file__).parent

DATABASE_PATH = BASE_DIR / "smart_notepad.db"

MIN_WORD_LENGTH = 2
MAX_SUGGESTIONS = 5
WORD_FREQUENCY_THRESHOLD = 1

WINDOW_TITLE = "Умный блокнот с ИИ-подсказками"
WINDOW_SIZE = "800x600"
FONT_FAMILY = "Arial"
FONT_SIZE = 11
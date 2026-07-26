from pathlib import Path

# Base Paths
BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
DATA_DIR.mkdir(parents=True, exist_ok=True)

JSON_PATH = DATA_DIR / "ai_companies.json"
CSV_PATH = DATA_DIR / "ai_companies.csv"
EXCEL_PATH = DATA_DIR / "ai_companies.xlsx"

# Scraping Targets & Headers
TARGET_URL = "https://www.aixploria.com/en/ultimate-list-ai/"
BASE_DOMAIN = "https://www.aixploria.com"

DEFAULT_HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/124.0.0.0 Safari/537.36"
    ),
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,*/*;q=0.8",
    "Accept-Language": "en-US,en;q=0.9",
    "Cache-Control": "max-age=0",
}

REQUEST_TIMEOUT = 15
REQUEST_DELAY = 1.0  # seconds between requests
MAX_RETRIES = 3

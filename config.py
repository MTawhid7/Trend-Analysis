from pathlib import Path
import os
from dotenv import load_dotenv

load_dotenv()

# --- Base Directories ---
BASE_DIR = Path(__file__).parent
OUTPUT_DIR = BASE_DIR / "outputs"
IMAGE_SAVE_DIR = OUTPUT_DIR / "images"
LOGS_DIR = BASE_DIR / "logs"

for p in (OUTPUT_DIR, IMAGE_SAVE_DIR, LOGS_DIR):
    p.mkdir(parents=True, exist_ok=True)

# --- Playwright / Scraping Config ---
DEFAULT_TIMEOUT = 60_000
USER_AGENT = os.getenv(
    "USER_AGENT",
    "Mozilla/5.0 (Macintosh; ARM Mac OS X 14_5) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0.0.0 Safari/537.36",
)

# --- AI Service API Configuration ---
MODELSLAB_API_KEY = os.getenv("MODELSLAB_API_KEY")
GOOGLE_SEARCH_API_KEY = os.getenv("GOOGLE_SEARCH_API_KEY")
SEARCH_ENGINE_ID = os.getenv("SEARCH_ENGINE_ID")
GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY")  # Optional key for Gemini AI extraction

# --- Configuration Validation ---
# These keys are required for the core pipeline (discovery and image generation).
if not MODELSLAB_API_KEY:
    raise ValueError("CONFIGURATION ERROR: 'MODELSLAB_API_KEY' is not set.")
if not GOOGLE_SEARCH_API_KEY:
    raise ValueError("CONFIGURATION ERROR: 'GOOGLE_SEARCH_API_KEY' is not set.")
if not SEARCH_ENGINE_ID:
    raise ValueError("CONFIGURATION ERROR: 'SEARCH_ENGINE_ID' is not set.")

# The Gemini API key is optional. Warn the user if it's missing but don't stop.
if not GOOGLE_API_KEY:
    print(
        "INFO: 'GOOGLE_API_KEY' not found. AI-powered extraction with Gemini will be skipped."
    )

# --- Logging Configuration ---
LOG_FILE = LOGS_DIR / "app.log"

# --- Site Map for Scraping (No longer used by main.py, but can be kept for reference) ---
SITE_MAP = {
    "vogue": "https://www.vogue.com/fashion/trends",
    "harpersbazaar": "https://www.harpersbazaar.com/fashion/trends/",
    "whowhatwear": "https://www.whowhatwear.com/fashion-trends",
}

# --- Prompt Template for Image Generation ---
PROMPT_TEMPLATE = (
    "High-fashion editorial photograph of a model showcasing a key look. "
    "Primary headline focus: '{headline}'. "
    "Featuring silhouettes like: {silhouettes}. "
    "Dominant fabrics are: {fabrics}. "
    "Key patterns include: {patterns}. "
    "Styled with accessories such as: {accessories}. "
    "The main color palette is: {colors}. "
    "General styling notes: {styling}. "
    "Shot details: {shot_details}. "
    "Atmosphere should be cinematic, high-resolution, professional studio lighting, editorial background."
)

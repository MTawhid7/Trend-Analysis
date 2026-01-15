import os
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
LOG_FILE = "fashion_trends_app.log"
MODEL_NAME = "gemini-2.5-flash"

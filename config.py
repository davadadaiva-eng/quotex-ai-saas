import os
from dotenv import load_dotenv

load_dotenv()

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
NEWS_API_KEY = os.getenv("NEWS_API_KEY")

# Trading settings
DEFAULT_SYMBOL = "EURUSD=X"  # Yahoo Finance symbol for EUR/USD
TIMEFRAME = "1h"
PERIOD = "5d"

if not GEMINI_API_KEY:
    print("Warning: GEMINI_API_KEY not found in .env file.")

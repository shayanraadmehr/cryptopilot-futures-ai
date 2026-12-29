import os
from dotenv import load_dotenv
load_dotenv()

BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN", "").strip()
ALLOWED_USER_ID = os.getenv("ALLOWED_TELEGRAM_USER_ID", "").strip()
SCAN_INTERVAL_SECONDS = max(30, int(os.getenv("SCAN_INTERVAL_SECONDS", "60")))
SYMBOLS = [x.strip().upper() for x in os.getenv("SYMBOLS", "BTCUSDT,ETHUSDT").split(",") if x.strip()]
MIN_CONFIDENCE = int(os.getenv("MIN_CONFIDENCE", "70"))
COOLDOWN_MINUTES = int(os.getenv("COOLDOWN_MINUTES", "45"))

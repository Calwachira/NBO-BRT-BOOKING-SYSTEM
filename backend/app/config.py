import os
from pathlib import Path
from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parents[2]          # project root
load_dotenv(ROOT / ".env")

if os.getenv("DATABASE_URL"):
    DATABASE_URL = os.environ["DATABASE_URL"]
else:                                               # default: SQLite file in <root>/data/
    (ROOT / "data").mkdir(exist_ok=True)
    DATABASE_URL = f"sqlite:///{(ROOT / 'data' / 'brt.db').as_posix()}"

FRONTEND_DIR = ROOT / "frontend"
SECRET_KEY = os.getenv("SECRET_KEY", "change-me-in-production")   # signs ticket QR codes
SMS_PROVIDER = os.getenv("SMS_PROVIDER", "console")
AT_USERNAME = os.getenv("AT_USERNAME", "sandbox")
AT_API_KEY = os.getenv("AT_API_KEY", "")
AT_SENDER_ID = os.getenv("AT_SENDER_ID", "")
CAPACITY, RESERVABLE = 80, 60   # bus size / seats open to advance booking

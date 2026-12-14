from pathlib import Path
import os
from dotenv import load_dotenv

load_dotenv()

BASE_DIR = Path(__file__).resolve().parent.parent
RAW_DATA_DIR = BASE_DIR / "data" / "raw"
PARSED_DIR = BASE_DIR / "data" / "processed" / "parsed"
ANALYSES_DIR = BASE_DIR / "data" / "processed" / "analyses"
INDEX_DIR = BASE_DIR / "data" / "index"
REPORTS_DIR = BASE_DIR / "reports"

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "").strip()
GEMINI_MODEL = os.getenv("GEMINI_MODEL", "gemini-3.5-flash").strip()
GEMINI_FALLBACK_MODEL = os.getenv("GEMINI_FALLBACK_MODEL", "gemini-3.5-flash-lite").strip()
EMBEDDING_MODEL = os.getenv("EMBEDDING_MODEL", "all-MiniLM-L6-v2").strip().rstrip("/")

CHUNK_SIZE = 900
CHUNK_OVERLAP = 150
TOP_K_DEFAULT = 5
MIN_TEXT_CHARS_PER_PAGE = 60

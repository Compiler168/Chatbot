import os
from dotenv import load_dotenv

# Load .env from project root (one level up from backend/)
_backend_dir = os.path.dirname(os.path.abspath(__file__))
_project_root = os.path.dirname(_backend_dir)
load_dotenv(os.path.join(_project_root, ".env"))

# Gemini Configuration
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "")
MODEL_NAME = os.getenv("GEMINI_MODEL_NAME", "gemini-2.5-flash")

# ChromaDB Configuration — default to absolute path inside backend/
CHROMA_DB_PATH = os.getenv(
    "CHROMA_DB_PATH",
    os.path.join(_backend_dir, "chroma_db")
)
# If a relative path was provided via env, make it absolute relative to backend dir
if not os.path.isabs(CHROMA_DB_PATH):
    CHROMA_DB_PATH = os.path.join(_backend_dir, CHROMA_DB_PATH)

COLLECTION_NAME = "university_knowledge"

# Server Configuration
HOST = os.getenv("HOST", "0.0.0.0")
PORT = int(os.getenv("PORT", 8000))

# ── Crawler Configuration ──────────────────────────────────────────
UNIVERSITY_BASE_URL = "https://ul.edu.pk"
CRAWL_MAX_PAGES = int(os.getenv("CRAWL_MAX_PAGES", 500))
CRAWL_DELAY_SECONDS = float(os.getenv("CRAWL_DELAY_SECONDS", 1.0))
CRAWL_TIMEOUT_SECONDS = int(os.getenv("CRAWL_TIMEOUT_SECONDS", 30))
PDF_DOWNLOAD_DIR = os.path.join(_backend_dir, "data", "pdfs")

# ── Chunker Configuration ──────────────────────────────────────────
CHUNK_SIZE = int(os.getenv("CHUNK_SIZE", 600))          # target tokens per chunk
CHUNK_OVERLAP = int(os.getenv("CHUNK_OVERLAP", 100))    # overlap tokens

# ── RAG / Search Configuration ─────────────────────────────────────
SEARCH_RESULTS_COUNT = int(os.getenv("SEARCH_RESULTS_COUNT", 8))
RELEVANCE_THRESHOLD = float(os.getenv("RELEVANCE_THRESHOLD", 1.5))  # ChromaDB L2 distance

# ── Paths ───────────────────────────────────────────────────────────
DATA_DIR = os.path.join(_backend_dir, "data")
CRAWL_MANIFEST_PATH = os.path.join(DATA_DIR, "crawl_manifest.json")

if not GEMINI_API_KEY or GEMINI_API_KEY == "your_gemini_api_key_here":
    print("CRITICAL WARNING: GEMINI_API_KEY is not set or invalid in .env file.")

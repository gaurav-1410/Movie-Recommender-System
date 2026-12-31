from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
RAW_DATA_DIR = PROJECT_ROOT / "data" / "raw"
ARTIFACT_DIR = PROJECT_ROOT / "artifacts"

MOVIES_FILE = "tmdb_5000_movies.csv"
CREDITS_FILE = "tmdb_5000_credits.csv"
CATALOG_FILE = "catalog.csv"
VECTORS_FILE = "vectors.npz"

MAX_FEATURES = 5000
DEFAULT_RECOMMENDATIONS = 5
TMDB_API_URL = "https://api.themoviedb.org/3/movie"
TMDB_IMAGE_URL = "https://image.tmdb.org/t/p/w500"
TMDB_TIMEOUT_SECONDS = 3

import json
from urllib.error import URLError
from urllib.request import Request, urlopen

from .config import TMDB_API_URL, TMDB_IMAGE_URL, TMDB_TIMEOUT_SECONDS


def fetch_poster(movie_id: int, token: str) -> str | None:
    """Return a poster URL, or None if credentials/API/image are unavailable."""
    if not token or not token.strip():
        return None

    # Use the exact ID rather than searching by title (which can return remakes).
    request = Request(
        f"{TMDB_API_URL}/{int(movie_id)}",
        headers={
            "Accept": "application/json",
            "Authorization": f"Bearer {token.strip()}",
        },
    )
    try:
        with urlopen(request, timeout=TMDB_TIMEOUT_SECONDS) as response:
            data = json.load(response)
    except (URLError, OSError, ValueError):
        return None

    path = data.get("poster_path") if isinstance(data, dict) else None
    if isinstance(path, str) and path.startswith("/") and not path.startswith("//"):
        return TMDB_IMAGE_URL + path
    return None

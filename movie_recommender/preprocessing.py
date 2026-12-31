import json
from pathlib import Path

import pandas as pd

from .config import CREDITS_FILE, MOVIES_FILE, RAW_DATA_DIR


def _names(value: str, limit: int | None = None) -> list[str]:
    return [entry["name"] for entry in json.loads(value)[:limit]]


def _director(value: str) -> list[str]:
    return [
        entry["name"] for entry in json.loads(value)
        if entry.get("job") == "Director"
    ][:1]


def _remove_spaces(names: list[str]) -> list[str]:
    return ["".join(name.split()) for name in names]


def prepare_movies(
    movies: pd.DataFrame, credits: pd.DataFrame
) -> pd.DataFrame:
    # Titles are not unique. Joining on IDs prevents incorrect credit matches.
    movie_columns = [
        "id", "title", "release_date", "overview", "genres", "keywords"
    ]
    credit_columns = ["movie_id", "cast", "crew"]
    merged = (
        movies[movie_columns]
        .rename(columns={"id": "movie_id"})
        .merge(
            credits[credit_columns], on="movie_id",
            how="inner", validate="one_to_one",
        )
        .dropna(subset=[
            "movie_id", "title", "overview", "genres", "keywords", "cast", "crew"
        ])
        .reset_index(drop=True)
    )
    merged["release_date"] = merged["release_date"].fillna("")

    def build_tags(row) -> str:
        names = (
            _names(row.genres)
            + _names(row.keywords)
            + _names(row.cast, limit=3)
            + _director(row.crew)
        )
        return " ".join(
            row.overview.split() + _remove_spaces(names)
        ).lower()

    merged["tags"] = [build_tags(row) for row in merged.itertuples(index=False)]
    return merged[["movie_id", "title", "release_date", "tags"]]


def load_and_prepare(raw_dir: Path = RAW_DATA_DIR) -> pd.DataFrame:
    raw_dir = Path(raw_dir)
    movies = pd.read_csv(raw_dir / MOVIES_FILE)
    credits = pd.read_csv(raw_dir / CREDITS_FILE)
    return prepare_movies(movies, credits)

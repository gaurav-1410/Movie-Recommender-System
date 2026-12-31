from dataclasses import dataclass
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.sparse import load_npz
from sklearn.metrics.pairwise import cosine_similarity

from .config import (
    ARTIFACT_DIR, CATALOG_FILE, DEFAULT_RECOMMENDATIONS, VECTORS_FILE,
)


@dataclass(frozen=True)
class Movie:
    movie_id: int
    title: str
    release_date: str

    @property
    def label(self) -> str:
        year = self.release_date[:4]
        return f"{self.title} ({year})" if year else f"{self.title} (ID {self.movie_id})"


class MovieRecommender:

    def __init__(self, artifact_dir: Path = ARTIFACT_DIR):
        artifact_dir = Path(artifact_dir)
        catalog = pd.read_csv(
            artifact_dir / CATALOG_FILE,
            keep_default_na=False,
            dtype={"movie_id": "int64", "title": str, "release_date": str},
        )
        required = {"movie_id", "title", "release_date"}
        if not required.issubset(catalog.columns):
            raise ValueError("The movie catalog is missing required columns.")
        self._vectors = load_npz(artifact_dir / VECTORS_FILE).tocsr()
        if (
            catalog.empty
            or len(catalog) != self._vectors.shape[0]
            or self._vectors.shape[1] == 0
            or catalog["movie_id"].duplicated().any()
        ):
            raise ValueError("Catalog and vectors are invalid or incompatible. Rebuild them.")

        self.movies = tuple(
            Movie(int(row.movie_id), row.title, row.release_date)
            for row in catalog.itertuples(index=False)
        )
        self._index = {movie.movie_id: i for i, movie in enumerate(self.movies)}

    def get_movie(self, movie_id: int) -> Movie:
        try:
            return self.movies[self._index[movie_id]]
        except KeyError:
            raise ValueError(f"Unknown movie ID: {movie_id}") from None

    def recommend(
        self, movie_id: int, limit: int = DEFAULT_RECOMMENDATIONS
    ) -> list[Movie]:
        self.get_movie(movie_id)  # Validate the ID before accessing its row.
        if limit < 0:
            raise ValueError("Recommendation limit cannot be negative.")

        index = self._index[movie_id]
        scores = cosine_similarity(self._vectors[index], self._vectors).ravel()
        ranking = np.argsort(-scores, kind="stable")
        return [
            self.movies[i] for i in ranking if i != index
        ][:limit]

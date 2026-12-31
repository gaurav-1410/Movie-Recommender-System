import argparse
from pathlib import Path

import numpy as np
from scipy.sparse import save_npz
from sklearn.feature_extraction.text import CountVectorizer

from .config import (
    ARTIFACT_DIR, CATALOG_FILE, MAX_FEATURES, RAW_DATA_DIR, VECTORS_FILE,
)
from .preprocessing import load_and_prepare


def train(
    raw_dir: Path = RAW_DATA_DIR, artifact_dir: Path = ARTIFACT_DIR
) -> tuple[int, int]:
    movies = load_and_prepare(raw_dir)
    vectorizer = CountVectorizer(
        max_features=MAX_FEATURES, stop_words="english", dtype=np.int32
    )
    vectors = vectorizer.fit_transform(movies["tags"]).tocsr()

    artifact_dir = Path(artifact_dir)
    artifact_dir.mkdir(parents=True, exist_ok=True)
    movies[["movie_id", "title", "release_date"]].to_csv(
        artifact_dir / CATALOG_FILE, index=False
    )
    save_npz(artifact_dir / VECTORS_FILE, vectors, compressed=True)
    return vectors.shape


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--raw-dir", type=Path, default=RAW_DATA_DIR)
    parser.add_argument("--artifact-dir", type=Path, default=ARTIFACT_DIR)
    args = parser.parse_args()
    count, features = train(args.raw_dir, args.artifact_dir)
    print(f"Built {count:,} movie vectors with {features:,} features.")
    print(f"Artifacts: {args.artifact_dir.resolve()}")


if __name__ == "__main__":
    main()

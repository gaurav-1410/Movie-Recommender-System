import tempfile
import unittest
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.sparse import csr_matrix, save_npz

from movie_recommender.config import CATALOG_FILE, VECTORS_FILE
from movie_recommender.recommender import MovieRecommender


class RecommenderTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.directory = Path(temp.name)
        pd.DataFrame({
            "movie_id": [10, 20, 30, 40],
            "title": ["Same title", "Same title", "Similar", "Unrelated"],
            "release_date": ["2010-01-01", "2020-02-02", "", "2022-01-01"],
        }).to_csv(self.directory / CATALOG_FILE, index=False)
        save_npz(
            self.directory / VECTORS_FILE,
            csr_matrix(np.array([[1, 0, 0], [1, 0, 0], [1, 1, 0], [0, 0, 1]])),
        )
        self.model = MovieRecommender(self.directory)

    def test_rank_and_exclude_selected_even_with_identical_vectors(self):
        self.assertEqual([m.movie_id for m in self.model.recommend(20)], [10, 30, 40])
        self.assertEqual([m.movie_id for m in self.model.recommend(10, 1)], [20])

    def test_duplicate_titles_are_distinguished(self):
        self.assertEqual(self.model.get_movie(10).label, "Same title (2010)")
        self.assertEqual(self.model.get_movie(20).label, "Same title (2020)")

    def test_zero_and_large_limits(self):
        self.assertEqual(self.model.recommend(20, 0), [])
        self.assertEqual(len(self.model.recommend(20, 100)), 3)

    def test_invalid_inputs(self):
        with self.assertRaisesRegex(ValueError, "Unknown movie"):
            self.model.recommend(999)
        with self.assertRaisesRegex(ValueError, "negative"):
            self.model.recommend(10, -1)

    def test_mismatched_artifacts(self):
        save_npz(self.directory / VECTORS_FILE, csr_matrix([[1, 0]]))
        with self.assertRaises(ValueError):
            MovieRecommender(self.directory)

    def test_missing_artifacts(self):
        (self.directory / CATALOG_FILE).unlink()
        with self.assertRaises(FileNotFoundError):
            MovieRecommender(self.directory)


if __name__ == "__main__":
    unittest.main()

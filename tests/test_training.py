import tempfile
import unittest
from pathlib import Path

import pandas as pd

from movie_recommender.config import CREDITS_FILE, MOVIES_FILE
from movie_recommender.recommender import MovieRecommender
from movie_recommender.train import train


class TrainingTests(unittest.TestCase):
    def test_build_and_reload_model(self):
        with tempfile.TemporaryDirectory() as temp:
            raw = Path(temp) / "raw"
            artifacts = Path(temp) / "artifacts"
            raw.mkdir()
            pd.DataFrame({
                "id": [1, 2, 3], "title": ["Alpha", "Beta", "Gamma"],
                "release_date": ["2010", "2011", "2012"],
                "overview": ["space planets", "space planets galaxies", "cooking dinner"],
                "genres": ["[]"] * 3, "keywords": ["[]"] * 3,
            }).to_csv(raw / MOVIES_FILE, index=False)
            pd.DataFrame({
                "movie_id": [3, 1, 2], "cast": ["[]"] * 3, "crew": ["[]"] * 3,
            }).to_csv(raw / CREDITS_FILE, index=False)
            rows, features = train(raw, artifacts)
            self.assertEqual(rows, 3)
            self.assertGreater(features, 0)
            model = MovieRecommender(artifacts)
            self.assertEqual(model.recommend(1, 1)[0].movie_id, 2)

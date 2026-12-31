import json
import unittest

import pandas as pd

from movie_recommender.preprocessing import prepare_movies


class PreprocessingTests(unittest.TestCase):
    def test_join_by_id_and_create_tags(self):
        names = lambda *values: json.dumps([{"name": name} for name in values])
        movies = pd.DataFrame([
            {
                "id": 10, "title": "Same title", "release_date": "2020-01-01",
                "overview": "Hello World", "genres": names("Science Fiction"),
                "keywords": names("Space Travel"),
            },
            {
                "id": 20, "title": "Same title", "release_date": "2021-01-01",
                "overview": "A story", "genres": names("Drama"), "keywords": "[]",
            },
            {
                "id": 30, "title": "No overview", "release_date": None,
                "overview": None, "genres": "[]", "keywords": "[]",
            },
        ])
        credits = pd.DataFrame([
            {"movie_id": 20, "cast": names("Another Actor"), "crew": "[]"},
            {
                "movie_id": 10, "cast": names("Actor One", "Actor Two", "Actor Three", "Actor Four"),
                "crew": json.dumps([
                    {"job": "Writer", "name": "Some Writer"},
                    {"job": "Director", "name": "Film Director"},
                    {"job": "Director", "name": "Another Director"},
                ]),
            },
            {"movie_id": 30, "cast": "[]", "crew": "[]"},
        ])
        result = prepare_movies(movies, credits)
        self.assertEqual(result["movie_id"].tolist(), [10, 20])
        self.assertEqual(
            result.iloc[0]["tags"],
            "hello world sciencefiction spacetravel actorone actortwo actorthree filmdirector",
        )
        self.assertEqual(result.iloc[1]["tags"], "a story drama anotheractor")


if __name__ == "__main__":
    unittest.main()

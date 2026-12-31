import io
import unittest
from unittest.mock import patch
from urllib.error import URLError

from movie_recommender.config import TMDB_TIMEOUT_SECONDS
from movie_recommender.tmdb import fetch_poster


class PosterTests(unittest.TestCase):
    @patch("movie_recommender.tmdb.urlopen")
    def test_missing_token_does_not_make_request(self, open_url):
        self.assertIsNone(fetch_poster(19995, ""))
        open_url.assert_not_called()

    @patch("movie_recommender.tmdb.urlopen")
    def test_fetch_poster_by_id(self, open_url):
        open_url.return_value = io.BytesIO(b'{"poster_path": "/poster.jpg"}')
        self.assertEqual(
            fetch_poster(19995, "test-token"),
            "https://image.tmdb.org/t/p/w500/poster.jpg",
        )
        request = open_url.call_args.args[0]
        self.assertTrue(request.full_url.endswith("/movie/19995"))
        self.assertEqual(request.headers["Authorization"], "Bearer test-token")
        self.assertEqual(open_url.call_args.kwargs["timeout"], TMDB_TIMEOUT_SECONDS)

    @patch("movie_recommender.tmdb.urlopen")
    def test_missing_poster_invalid_json_or_failed_request(self, open_url):
        for payload in [b'{"poster_path": null}', b"wrong", b"[]", b'{"poster_path": "//bad"}']:
            open_url.return_value = io.BytesIO(payload)
            self.assertIsNone(fetch_poster(19995, "test-token"))
        open_url.side_effect = URLError("offline")
        self.assertIsNone(fetch_poster(19995, "test-token"))


if __name__ == "__main__":
    unittest.main()

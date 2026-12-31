# Movie Recommender System

A content-based movie recommendation system built with Python, scikit-learn, and Streamlit. The application recommends five similar movies based on a selected movie and displays their posters using the TMDb API.

## Features

- Search and select movies from a catalog of 4,800 titles.
- Get recommendations using cosine similarity.
- View movie posters through the TMDb API.
- Train and run the recommendation model independently.
- Manage Python dependencies with uv.

## Tech Stack

- Python
- Streamlit
- Pandas and NumPy
- scikit-learn and SciPy
- TMDb API

## Project Structure

```text
movie/
├── app.py
├── pyproject.toml
├── uv.lock
├── README.md
├── movie_recommender/
│   ├── __init__.py
│   ├── config.py
│   ├── preprocessing.py
│   ├── train.py
│   ├── recommender.py
│   └── tmdb.py
├── data/
│   └── raw/
│       ├── tmdb_5000_movies.csv
│       └── tmdb_5000_credits.csv
├── artifacts/
│   ├── catalog.csv
│   └── vectors.npz
├── notebooks/
├── tests/
└── .streamlit/
```

## Getting Started

Make sure Python 3.12 and [uv](https://docs.astral.sh/uv/) are installed. Open a terminal in the project directory.

### Install dependencies

```bash
uv sync
```

### Train the model

```bash
uv run python -m movie_recommender.train
```

This generates the movie catalog and feature vectors in the `artifacts/` directory.

### Configure the TMDb API (optional)

Create a file named `.streamlit/secrets.toml` and add your TMDb API Read Access Token:

```toml
[tmdb]
token = "YOUR_TMDB_API_READ_ACCESS_TOKEN"
```

Recommendations work without a token, but poster images will not be available.

### Run the application

```bash
uv run streamlit run app.py
```

Open [http://localhost:8501](http://localhost:8501) in your browser.

## How It Works

1. Movie and credits datasets are merged using unique movie IDs.
2. Movie overviews, genres, keywords, cast members, and directors are combined into text tags.
3. CountVectorizer converts the tags into numerical feature vectors.
4. Cosine similarity identifies the five movies most similar to the selected movie.
5. The Streamlit application displays the recommendations with optional posters.

## Dataset

The project uses the TMDb 5000 Movie Dataset, consisting of the movies and credits CSV files in `data/raw/`.

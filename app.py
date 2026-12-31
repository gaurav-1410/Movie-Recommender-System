import os
from zipfile import BadZipFile

import streamlit as st
from streamlit.errors import StreamlitSecretNotFoundError

from movie_recommender.config import DEFAULT_RECOMMENDATIONS
from movie_recommender.recommender import MovieRecommender
from movie_recommender.tmdb import fetch_poster


@st.cache_resource
def load_recommender() -> MovieRecommender:
    return MovieRecommender()


@st.cache_data(ttl=3600, show_spinner=False)
def get_poster(movie_id: int, token: str) -> str | None:
    return fetch_poster(movie_id, token)


def get_tmdb_token() -> str:
    """Accept an environment variable or Streamlit secrets without requiring either."""
    token = os.environ.get("TMDB_TOKEN", "").strip()
    if token:
        return token
    try:
        return str(st.secrets["tmdb"]["token"]).strip()
    except (KeyError, FileNotFoundError, StreamlitSecretNotFoundError):
        return ""


def main() -> None:
    st.set_page_config(page_title="Movie Recommender System", page_icon="🎬")
    st.title("🎬 Movie Recommender System")

    try:
        recommender = load_recommender()
    except (OSError, ValueError, EOFError, BadZipFile) as error:
        st.error("Model files are missing or invalid. Rebuild the model, then restart the app.")
        st.code("python -m movie_recommender.train", language="bash")
        st.caption(str(error))
        st.stop()
        return

    token = get_tmdb_token()
    if not token:
        st.info("Poster images are optional. Add a TMDb token to enable them.")

    movie_ids = [
        movie.movie_id
        for movie in sorted(recommender.movies, key=lambda movie: movie.label.casefold())
    ]
    selected_id = st.selectbox(
        "Select a movie",
        movie_ids,
        format_func=lambda movie_id: recommender.get_movie(movie_id).label,
    )

    if st.button("Recommend", type="primary"):
        recommendations = recommender.recommend(selected_id, DEFAULT_RECOMMENDATIONS)
        if not recommendations:
            st.warning("No other movies are available in the catalog.")
            return

        st.subheader("Similar movies")
        with st.spinner("Finding movies and checking posters…"):
            for column, movie in zip(st.columns(len(recommendations)), recommendations):
                with column:
                    poster = get_poster(movie.movie_id, token) if token else None
                    if poster:
                        st.image(poster, use_container_width=True)
                    else:
                        st.caption("Poster unavailable")
                    st.markdown(f"**{movie.title}**")
                    if movie.release_date:
                        st.caption(movie.release_date[:4])


if __name__ == "__main__":
    main()

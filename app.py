import streamlit as st
import pickle
import requests
import os

MOVIES_URL = "https://drive.google.com/uc?id=1v3HkTQ8Y6_ZnuzDiFRK3JAjPLTWzDnZ_&export=download"
SIMILARITY_URL = "https://drive.google.com/uc?id=1i5T3vzPMkHiNO082ZXWBJRZu3rN7xIMO&export=download"

token = st.secrets["tmdb"]["token"]

search_url  = "https://api.themoviedb.org/3/search/movie"
image_base_url = "https://image.tmdb.org/t/p/w500"

headers = {
    "accept": "application/json",
    "Authorization": f"Bearer {token}"
}

def download_file(url, filename):
    response = requests.get(url, stream=True)
    if "text/html" in response.headers.get("Content-Type", ""):
        raise ValueError(f"Downloaded content is HTML, not binary. Check the link: {url}")
    with open(filename, "wb") as f:
        for chunk in response.iter_content(chunk_size=8192):
            if chunk:
                f.write(chunk)

def fetch_poster(movie_name):
    params = {
        "query": movie_name
    }
    response = requests.get(search_url, headers=headers, params=params)
    data = response.json()
    if data['results']:
        poster_path = data['results'][0].get('poster_path')
        if poster_path:
            return image_base_url + poster_path
    return None

def recommend(movie):
    movie_index = movies[movies['title'] == movie].index[0]
    distances = similarity[movie_index]
    movies_list = sorted(list(enumerate(distances)), reverse= True, key= lambda x:x[1])[1:6]

    recommended_movies = []
    recommended_posters  = []

    for i in movies_list:
        title = movies.iloc[i[0]].title
        recommended_movies.append(title)
        recommended_posters.append(fetch_poster(title))
    return recommended_movies, recommended_posters

if not os.path.exists("movies.pkl"):
    download_file(MOVIES_URL, "movies.pkl")

if not os.path.exists("similarity.pkl"):
    download_file(SIMILARITY_URL, "similarity.pkl")

with open("movies.pkl", "rb") as f:
    movies = pickle.load(f)

with open("similarity.pkl", "rb") as f:
    similarity = pickle.load(f)

st.title('🎬 Movie Recommender System')

selected_movie_name = st.selectbox(
    'Select Movies',
    movies['title'].values
)

if st.button('Recommend'):
    names, posters = recommend(selected_movie_name)
    cols = st.columns(5)  

    for i in range(5):
        with cols[i]:
            st.text(names[i])
            if posters[i]:
                st.image(posters[i], width=120)
            else:
                st.write("No image")

import streamlit as st
import pickle
import requests
import os

token = st.secrets["tmdb"]["token"]

search_url  = "https://api.themoviedb.org/3/search/movie"
image_base_url = "https://image.tmdb.org/t/p/w500"

headers = {
    "accept": "application/json",
    "Authorization": f"Bearer {token}"
}

def download_from_gdrive(file_id, filename):
    """Download a file from Google Drive that may require confirmation."""
    def get_confirm_token(response):
        for key, value in response.cookies.items():
            if key.startswith("download_warning"):
                return value
        return None

    def save_response_content(response, destination):
        CHUNK_SIZE = 32768
        with open(destination, "wb") as f:
            for chunk in response.iter_content(CHUNK_SIZE):
                if chunk:
                    f.write(chunk)

    URL = "https://docs.google.com/uc?export=download"

    session = requests.Session()
    response = session.get(URL, params={'id': file_id}, stream=True)
    token = get_confirm_token(response)

    if token:
        params = {'id': file_id, 'confirm': token}
        response = session.get(URL, params=params, stream=True)

    save_response_content(response, filename)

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

# movies = pickle.load(open('movies.pkl', 'rb'))
# similarity = pickle.load(open('similarity.pkl', 'rb'))

MOVIES_FILE_ID = "1v3HkTQ8Y6_ZnuzDiFRK3JAjPLTWzDnZ_"
SIMILARITY_FILE_ID = "1i5T3vzPMkHiNO082ZXWBJRZu3rN7xIMO"

if not os.path.exists("movies.pkl"):
    download_from_gdrive(MOVIES_FILE_ID, "movies.pkl")
if not os.path.exists("similarity.pkl"):
    download_from_gdrive(SIMILARITY_FILE_ID, "similarity.pkl")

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

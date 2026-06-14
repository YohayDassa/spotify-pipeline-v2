import requests
import os
from dotenv import load_dotenv

load_dotenv()

CLIENT_ID = os.getenv("SPOTIFY_CLIENT_ID")
CLIENT_SECRET = os.getenv("SPOTIFY_CLIENT_SECRET")

def get_access_token():
    url = "https://accounts.spotify.com/api/token"
    response = requests.post(url, data={
        "grant_type": "client_credentials",
        "client_id": CLIENT_ID,
        "client_secret": CLIENT_SECRET
    })
    token = response.json()["access_token"]
    print("Access Token: OK ✓")
    return token

def get_top_tracks(token, artist_name, country="Unknown"):
    url = "https://api.spotify.com/v1/search"
    headers = {"Authorization": f"Bearer {token}"}
    params = {
        "q": artist_name,
        "type": "track",
        "market": "IL",
        "limit": 10
    }
    response = requests.get(url, headers=headers, params=params)
    data = response.json()
    tracks = data["tracks"]["items"]

    # הוספת המדינה לכל שיר
    for track in tracks:
        track["artist_country"] = country

    print(f"\n--- Top tracks for: {artist_name} ({country}) ---")
    for i, track in enumerate(tracks, 1):
        print(f"{i}. {track['name']} — {track['artists'][0]['name']}")

    return tracks


import json
from datetime import datetime

def save_to_data_lake(data, artist_name):
    # יצירת תיקיית data_lake אם לא קיימת
    os.makedirs("data_lake/raw", exist_ok=True)
    
    # שם קובץ עם תאריך ושעה — כך נדע מתי נשלף
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = f"data_lake/raw/{artist_name.replace(' ', '_')}_{timestamp}.json"
    
    with open(filename, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    
    print(f"\n✅ נשמר בהצלחה: {filename}")
    return filename

ARTISTS_WITH_COUNTRY = [
    {"name": "BNXN",        "country": "Nigeria"},
    {"name": "Burna Boy",   "country": "Nigeria"},
    {"name": "Teddy Afro",  "country": "Ethiopia"},
    {"name": "WizKid",      "country": "Nigeria"},
    {"name": "Popcaan",     "country": "Jamaica"},
    {"name": "Vybz Kartel", "country": "Jamaica"},
    {"name": "Bad Bunny",   "country": "Puerto Rico"},
    {"name": "Bizi Bee",    "country": "Israel"},
    {"name": "Ofek Adank",  "country": "Israel"},
]


import random

ARTIST_GENRES = {
    "BNXN":        {"genre": "Afrobeats",   "energy": (0.7, 0.9), "danceability": (0.7, 0.9), "tempo": (95, 115),  "valence": (0.6, 0.9), "acousticness": (0.1, 0.3)},
    "Burna Boy":   {"genre": "Afrobeats",   "energy": (0.7, 0.9), "danceability": (0.7, 0.9), "tempo": (90, 110),  "valence": (0.5, 0.8), "acousticness": (0.1, 0.3)},
    "Teddy Afro":  {"genre": "Ethiopian",   "energy": (0.4, 0.6), "danceability": (0.5, 0.7), "tempo": (70, 95),   "valence": (0.4, 0.7), "acousticness": (0.4, 0.7)},
    "WizKid":      {"genre": "Afrobeats",   "energy": (0.6, 0.8), "danceability": (0.7, 0.9), "tempo": (90, 110),  "valence": (0.6, 0.9), "acousticness": (0.1, 0.3)},
    "Popcaan":     {"genre": "Dancehall",   "energy": (0.7, 0.9), "danceability": (0.7, 0.9), "tempo": (80, 100),  "valence": (0.5, 0.8), "acousticness": (0.1, 0.3)},
    "Vybz Kartel": {"genre": "Dancehall",   "energy": (0.7, 0.9), "danceability": (0.7, 0.9), "tempo": (80, 100),  "valence": (0.4, 0.7), "acousticness": (0.1, 0.2)},
    "Bad Bunny":   {"genre": "Reggaeton",   "energy": (0.6, 0.9), "danceability": (0.7, 0.9), "tempo": (90, 120),  "valence": (0.4, 0.8), "acousticness": (0.1, 0.3)},
    "Bizi Bee":    {"genre": "Israeli Pop", "energy": (0.5, 0.7), "danceability": (0.5, 0.7), "tempo": (85, 110),  "valence": (0.4, 0.7), "acousticness": (0.2, 0.4)},
    "Ofek Adank":  {"genre": "Israeli Pop", "energy": (0.5, 0.7), "danceability": (0.5, 0.7), "tempo": (85, 110),  "valence": (0.4, 0.7), "acousticness": (0.2, 0.4)},
}

def generate_audio_features(tracks, artist_name):
    genre_data = ARTIST_GENRES.get(artist_name, {
        "genre": "Unknown", "energy": (0.5, 0.7), "danceability": (0.5, 0.7),
        "tempo": (85, 110), "valence": (0.4, 0.7), "acousticness": (0.2, 0.4)
    })
    features = []
    for track in tracks:
        features.append({
            "track_id":     track["id"],
            "genre":        genre_data["genre"],
            "energy":       round(random.uniform(*genre_data["energy"]), 3),
            "danceability": round(random.uniform(*genre_data["danceability"]), 3),
            "tempo":        round(random.uniform(*genre_data["tempo"]), 1),
            "valence":      round(random.uniform(*genre_data["valence"]), 3),
            "acousticness": round(random.uniform(*genre_data["acousticness"]), 3),
        })
    print(f"✅ Audio Features מדומים: {len(features)} שירים עבור {artist_name}")
    return features


token = get_access_token()

all_tracks = []
all_features = []

for artist in ARTISTS_WITH_COUNTRY:
    tracks = get_top_tracks(token, artist["name"], artist["country"])
    save_to_data_lake(tracks, artist["name"])
    all_tracks.extend(tracks)
    features = generate_audio_features(tracks, artist["name"])
    all_features.extend(features)

save_to_data_lake(all_features, "audio_features")
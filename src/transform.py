import json
import os
import pandas as pd
from pathlib import Path

def load_raw_files():
    raw_path = Path("data_lake/raw")
    all_tracks = []
    all_features = []

    for file in raw_path.glob("*.json"):
        with open(file, "r", encoding="utf-8") as f:
            data = json.load(f)
            if "audio_features" in file.name:
                all_features.extend(data)
            else:
                all_tracks.extend(data)

    print(f"✅ נטענו {len(all_tracks)} שירים ו-{len(all_features)} audio features")
    return all_tracks, all_features


def build_dim_artists(all_tracks):
    """בונה טבלת אמנים ייחודיים"""
    artists = []
    for track in all_tracks:
        for artist in track["artists"]:
            artists.append({
                "artist_id": artist["id"],
                "artist_name": artist["name"]
            })
    
    df = pd.DataFrame(artists)
    df = df.drop_duplicates(subset="artist_id")
    print(f"✅ dim_artists: {len(df)} אמנים ייחודיים")
    return df

def build_dim_tracks(all_tracks):
    tracks = []
    for track in all_tracks:
        tracks.append({
            "track_id":       track["id"],
            "track_name":     track["name"],
            "duration_ms":    track["duration_ms"],
            "explicit":       track["explicit"],
            "artist_country": track.get("artist_country", "Unknown")
        })
    
    df = pd.DataFrame(tracks)
    df = df.drop_duplicates(subset="track_id")
    print(f"✅ dim_tracks: {len(df)} שירים ייחודיים")
    return df

def build_dim_albums(all_tracks):
    """בונה טבלת אלבומים"""
    albums = []
    for track in all_tracks:
        album = track["album"]
        albums.append({
            "album_id": album["id"],
            "album_name": album["name"],
            "release_date": album["release_date"],
            "total_tracks": album["total_tracks"]
        })
    
    df = pd.DataFrame(albums)
    df = df.drop_duplicates(subset="album_id")
    print(f"✅ dim_albums: {len(df)} אלבומים ייחודיים")
    return df

def build_fact_tracks(all_tracks):
    """בונה את טבלת העובדות המרכזית"""
    facts = []
    for rank, track in enumerate(all_tracks, 1):
        facts.append({
            "track_id": track["id"],
            "artist_id": track["artists"][0]["id"],
            "album_id": track["album"]["id"],
            "rank": rank,
            "popularity": track.get("popularity", 0)
        })
    
    df = pd.DataFrame(facts)
    print(f"✅ fact_tracks: {len(df)} רשומות")
    return df

def build_dim_audio_features(all_features):
    """בונה טבלת Audio Features"""
    if not all_features:
        print("⚠️ אין Audio Features")
        return pd.DataFrame()
    
    df = pd.DataFrame(all_features)
    df = df.drop_duplicates(subset="track_id")
    print(f"✅ dim_audio_features: {len(df)} שירים")
    return df


def save_to_processed(dim_artists, dim_tracks, dim_albums, fact_tracks, dim_audio_features=None):
    os.makedirs("data_lake/processed", exist_ok=True)
    
    dim_artists.to_csv("data_lake/processed/dim_artists.csv", index=False)
    dim_tracks.to_csv("data_lake/processed/dim_tracks.csv", index=False)
    dim_albums.to_csv("data_lake/processed/dim_albums.csv", index=False)
    fact_tracks.to_csv("data_lake/processed/fact_tracks.csv", index=False)
    
    if dim_audio_features is not None and not dim_audio_features.empty:
        dim_audio_features.to_csv("data_lake/processed/dim_audio_features.csv", index=False)
    
    print("\n✅ כל הטבלאות נשמרו!")
    


all_tracks, all_features = load_raw_files()
dim_artists = build_dim_artists(all_tracks)
dim_tracks = build_dim_tracks(all_tracks)
dim_albums = build_dim_albums(all_tracks)
fact_tracks = build_fact_tracks(all_tracks)
dim_audio_features = build_dim_audio_features(all_features)
save_to_processed(dim_artists, dim_tracks, dim_albums, fact_tracks, dim_audio_features)
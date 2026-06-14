import pandas as pd
from pathlib import Path

def run_quality_checks():
    print("🔍 מריץ Data Quality Checks...\n")
    errors = []

    # טוען את הטבלאות
    dim_artists        = pd.read_csv("data_lake/processed/dim_artists.csv")
    dim_tracks         = pd.read_csv("data_lake/processed/dim_tracks.csv")
    dim_albums         = pd.read_csv("data_lake/processed/dim_albums.csv")
    fact_tracks        = pd.read_csv("data_lake/processed/fact_tracks.csv")
    dim_audio_features = pd.read_csv("data_lake/processed/dim_audio_features.csv")

    # בדיקה 1: האם יש שורות בכל טבלה?
    for name, df in [("dim_artists", dim_artists), ("dim_tracks", dim_tracks),
                     ("dim_albums", dim_albums), ("fact_tracks", fact_tracks)]:
        if len(df) == 0:
            errors.append(f"❌ {name} ריקה לחלוטין!")
        else:
            print(f"✅ {name}: {len(df)} שורות")

    # בדיקה 2: האם יש ערכים חסרים בעמודות קריטיות?
    critical_cols = {
        "dim_artists":  ["artist_id", "artist_name"],
        "dim_tracks":   ["track_id", "track_name"],
        "fact_tracks":  ["track_id", "artist_id", "album_id"],
    }
    for table, cols in critical_cols.items():
        df = eval(table.replace("-", "_"))
        for col in cols:
            nulls = df[col].isnull().sum()
            if nulls > 0:
                errors.append(f"❌ {table}.{col}: {nulls} ערכים חסרים")
            else:
                print(f"✅ {table}.{col}: אין ערכים חסרים")

    # בדיקה 3: האם מספר השירים הגיוני? (לפחות 50)
    if len(dim_tracks) < 50:
        errors.append(f"❌ מספר שירים נמוך מדי: {len(dim_tracks)}")
    else:
        print(f"✅ מספר שירים תקין: {len(dim_tracks)}")

    # בדיקה 4: האם כל ה-track_ids ב-fact קיימים ב-dim_tracks?
    missing = set(fact_tracks["track_id"]) - set(dim_tracks["track_id"])
    if missing:
        errors.append(f"❌ {len(missing)} track_ids ב-fact_tracks לא קיימים ב-dim_tracks")
    else:
        print(f"✅ כל ה-track_ids תקינים")

    # בדיקה 5: האם Audio Features בטווח תקין?
    for col in ["energy", "danceability", "valence", "acousticness"]:
        out_of_range = dim_audio_features[
            (dim_audio_features[col] < 0) | (dim_audio_features[col] > 1)
        ]
        if len(out_of_range) > 0:
            errors.append(f"❌ {col}: {len(out_of_range)} ערכים מחוץ לטווח 0-1")
        else:
            print(f"✅ {col}: כל הערכים בטווח תקין")

    # סיכום
    print("\n" + "="*40)
    if errors:
        print(f"⚠️  נמצאו {len(errors)} בעיות:")
        for e in errors:
            print(f"   {e}")
        return False
    else:
        print("🎉 כל הבדיקות עברו בהצלחה! הנתונים תקינים.")
        return True

run_quality_checks()
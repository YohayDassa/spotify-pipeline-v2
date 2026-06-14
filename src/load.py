import snowflake.connector
import pandas as pd
import os
from dotenv import load_dotenv

load_dotenv()

def get_snowflake_connection():
    conn = snowflake.connector.connect(
        account=os.getenv("SNOWFLAKE_ACCOUNT"),
        user=os.getenv("SNOWFLAKE_USER"),
        password=os.getenv("SNOWFLAKE_PASSWORD"),
        database=os.getenv("SNOWFLAKE_DATABASE"),
        schema=os.getenv("SNOWFLAKE_SCHEMA"),
        warehouse=os.getenv("SNOWFLAKE_WAREHOUSE")
    )
    print("✅ התחברות ל-Snowflake הצליחה!")
    return conn

def load_table(conn, df, table_name):
    cursor = conn.cursor()
    
    cursor.execute(f"TRUNCATE TABLE {table_name}")
    
    for _, row in df.iterrows():
        # תיקון גרשיים בתוך טקסט
        values = ", ".join([f"$${str(v)}$$" for v in row.values])
        cursor.execute(f"INSERT INTO {table_name} VALUES ({values})")
    
    print(f"✅ {table_name}: {len(df)} שורות נטענו")
    cursor.close()

def run_load():
    dim_artists       = pd.read_csv("data_lake/processed/dim_artists.csv")
    dim_tracks        = pd.read_csv("data_lake/processed/dim_tracks.csv")
    dim_albums        = pd.read_csv("data_lake/processed/dim_albums.csv")
    fact_tracks       = pd.read_csv("data_lake/processed/fact_tracks.csv")
    dim_audio_features = pd.read_csv("data_lake/processed/dim_audio_features.csv")

    conn = get_snowflake_connection()
    load_table(conn, dim_artists,        "DIM_ARTISTS")
    load_table(conn, dim_tracks,         "DIM_TRACKS")
    load_table(conn, dim_albums,         "DIM_ALBUMS")
    load_table(conn, fact_tracks,        "FACT_TRACKS")
    load_table(conn, dim_audio_features, "DIM_AUDIO_FEATURES")
    conn.close()
    print("\n🎉 כל הנתונים נטענו ל-Snowflake!")

run_load()
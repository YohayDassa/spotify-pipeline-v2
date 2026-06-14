from airflow import DAG
from airflow.operators.python import PythonOperator
from datetime import datetime, timedelta
import sys

sys.path.insert(0, '/opt/airflow/src')

default_args = {
    'owner': 'airflow',
    'retries': 1,
    'retry_delay': timedelta(minutes=5)
}

def run_extract():
    import extract
    token = extract.get_access_token()
    artists = [
        "BNXN", "Burna Boy", "Teddy Afro",
        "WizKid", "Popcaan", "Vybz Kartel",
        "Bad Bunny", "Bizi Bee", "Ofek Adank"
    ]
    for artist in artists:
        tracks = extract.get_top_tracks(token, artist)
        extract.save_to_data_lake(tracks, artist)

def run_transform():
    import transform
    all_tracks = transform.load_raw_files()
    dim_artists = transform.build_dim_artists(all_tracks)
    dim_tracks = transform.build_dim_tracks(all_tracks)
    dim_albums = transform.build_dim_albums(all_tracks)
    fact_tracks = transform.build_fact_tracks(all_tracks)
    transform.save_to_processed(dim_artists, dim_tracks, dim_albums, fact_tracks)

def run_quality_checks():
    import sys
    sys.path.insert(0, '/opt/airflow/src')
    import quality_checks
    passed = quality_checks.run_quality_checks()
    if not passed:
        raise ValueError("❌ Data Quality Checks נכשלו! הטעינה ל-Snowflake בוטלה.")

# בתוך ה-DAG, הוסף את ה-task:
quality_task = PythonOperator(
    task_id='quality_checks',
    python_callable=run_quality_checks
)

# ועדכן את הסדר:
#extract_task >> transform_task >> quality_task >> load_task

def run_load():
    import load
    load.run_load()

with DAG(
    dag_id='spotify_pipeline',
    default_args=default_args,
    description='Spotify Artist Insights Pipeline',
    schedule_interval='0 7 * * *',
    start_date=datetime(2026, 1, 1),
    catchup=False
) as dag:

    extract_task = PythonOperator(
        task_id='extract',
        python_callable=run_extract
    )

    transform_task = PythonOperator(
        task_id='transform',
        python_callable=run_transform
    )

    load_task = PythonOperator(
        task_id='load',
        python_callable=run_load
    )

    extract_task >> transform_task >> quality_task >> load_task

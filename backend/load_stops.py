import psycopg
import zipfile
import pandas as pd
import requests        
        
URL = "https://gtfs.mot.gov.il/gtfsfiles/israel-public-transportation.zip"
ZIP_FILE = "gtfs.zip"
COLUMNS = ["stop_id", "stop_code", "stop_name", "stop_desc", "stop_lat", "stop_lon", "location_type", "parent_station"]  # your turn: add the other six

def download_gtfs():
    with requests.get(URL, stream=True, timeout=60) as response:
        response.raise_for_status()
        with open(ZIP_FILE, "wb") as f:
            for chunk in response.iter_content(chunk_size=8 * 1024 * 1024):
                f.write(chunk)

def read_stops():
    with zipfile.ZipFile(ZIP_FILE) as z, z.open("stops.txt") as f:
        stops = pd.read_csv(f, usecols=COLUMNS, encoding="utf-8-sig",
                            dtype={"stop_code": str, "location_type": "Int64", "parent_station": "Int64"})
    stops = stops.astype(object).where(stops.notna(), None)
    return list(stops[COLUMNS].itertuples(index=False, name=None))

def save_stops(rows):
    # your turn: connect, DELETE the old rows, executemany the INSERT
    with psycopg.connect("dbname=transit") as conn:
        with conn.cursor() as cur:
            cur.execute("DELETE FROM stops")
            cur.executemany(
                "INSERT INTO stops (stop_id, stop_code, stop_name, stop_desc, stop_lat, stop_lon, location_type, parent_station) VALUES (%s, %s, %s, %s, %s, %s, %s, %s)",
                rows
            )

download_gtfs()
save_stops(read_stops())
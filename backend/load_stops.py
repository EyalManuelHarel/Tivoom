import psycopg
import zipfile
import pandas as pd
import requests        
        
URL = "https://gtfs.mot.gov.il/gtfsfiles/israel-public-transportation.zip"
ZIP_FILE = "gtfs.zip"
ORIGINAL_COLUMNS = ["stop_id", "stop_code", "stop_name", "stop_desc", "stop_lat", "stop_lon", "location_type", "parent_station"]
i = ORIGINAL_COLUMNS.index("stop_desc")
FINAL_COLUMNS = ORIGINAL_COLUMNS[:i] + ["stop_street", "stop_city", "stop_platform", "stop_floor"] + ORIGINAL_COLUMNS[i + 1:]
STOP_DESC_PATTERN = r"^\s*רחוב:\s*(?P<stop_street>.*?)\s*עיר:\s*(?P<stop_city>.*?)\s*רציף:\s*(?P<stop_platform>.*?)\s*קומה:\s*(?P<stop_floor>.*?)\s*$"

def download_gtfs():
    with requests.get(URL, stream=True, timeout=60) as response:
        response.raise_for_status()
        with open(ZIP_FILE, "wb") as f:
            for chunk in response.iter_content(chunk_size=8 * 1024 * 1024):
                f.write(chunk)

def read_stops():
    with zipfile.ZipFile(ZIP_FILE) as z, z.open("stops.txt") as f:
        stops = pd.read_csv(f, usecols=ORIGINAL_COLUMNS, encoding="utf-8-sig", 
                            dtype={"stop_code": str, "location_type": "Int64", "parent_station": "Int64"})

    # extract stop_street, stop_city, stop_platform, and stop_floor from stop_desc
    extracted = stops["stop_desc"].str.extract(STOP_DESC_PATTERN)
    
    # check for rows that didn't match the regex pattern
    has_desc = stops["stop_desc"].notna()
    no_match = extracted["stop_city"].isna()
    total_unmatched = (has_desc & no_match).sum()
    if (total_unmatched > 0):
        raise ValueError(f"{total_unmatched} rows has stop_desc but did not match the expected regex pattern (STOP_DESC_PATTERN). Please check the data format.")
    stops = stops.join(extracted.replace("", pd.NA)) # replace empty strings with Pandas NA and add to stops DataFrame
    stops = stops.astype(object).where(stops.notna(), None) # convert Pandas NA to Python None for PostgreSQL compatibility
    return list(stops[FINAL_COLUMNS].itertuples(index=False, name=None)) # convert DataFrame to list of tuples for PostgreSQL insertion

def save_stops(rows):
    with psycopg.connect("dbname=transit") as conn:
        with conn.cursor() as cur:
            cur.execute("DELETE FROM stops")
            cur.executemany(
                f"INSERT INTO stops ({', '.join(FINAL_COLUMNS)}) VALUES ({', '.join(['%s'] * len(FINAL_COLUMNS))})", # use fstring to dynamically generate the SQL query with the correct number of placeholders
                rows
            )

download_gtfs()
save_stops(read_stops())
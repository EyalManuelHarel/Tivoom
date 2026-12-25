import psycopg
from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from psycopg.rows import dict_row

app = FastAPI()

@app.get("/api/stops")
def search_stops(q: str):
    with psycopg.connect("dbname=transit", row_factory=dict_row) as conn:
        with conn.cursor() as cur:
            cur.execute(
                """
                SELECT stop_id, stop_code, stop_name, stop_desc, stop_lat, stop_lon, location_type, parent_station
                FROM stops
                WHERE location_type = 0
                  AND (stop_name ILIKE %s OR stop_code = %s OR stop_desc ILIKE %s)
                ORDER BY stop_name
                LIMIT 50
                """,
                (f"%{q}%", q, f"%{q}%"),
            )
            return cur.fetchall()

app.mount("/", StaticFiles(directory="frontend", html=True))
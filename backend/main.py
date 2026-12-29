import psycopg
from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from psycopg.rows import dict_row
from load_stops import FINAL_COLUMNS

app = FastAPI()

@app.get("/api/stops")
def search_stops(q: str):
    with psycopg.connect("dbname=transit", row_factory=dict_row) as conn:
        with conn.cursor() as cur:
            cur.execute(
                """
                SELECT """ + ", ".join(FINAL_COLUMNS) + """
                FROM stops
                WHERE location_type = 0
                  AND (stop_name ILIKE %s OR stop_code = %s OR stop_street ILIKE %s)
                ORDER BY stop_name
                LIMIT 50
                """,
                (f"%{q}%", q, f"%{q}%"),
            )
            return cur.fetchall()

app.mount("/", StaticFiles(directory="frontend", html=True))
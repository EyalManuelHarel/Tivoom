import psycopg

with psycopg.connect("dbname=transit") as conn:
    with conn.cursor() as cur:
        cur.execute("SELECT * FROM stops")
        row = cur.fetchall()
        print(row)
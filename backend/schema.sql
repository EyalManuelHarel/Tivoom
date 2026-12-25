CREATE TABLE IF NOT EXISTS stops (
    stop_id INTEGER PRIMARY KEY,
    stop_code TEXT,
    stop_name TEXT NOT NULL,
    stop_desc TEXT,
    stop_lat DOUBLE PRECISION NOT NULL,
    stop_lon DOUBLE PRECISION NOT NULL,
    location_type SMALLINT NOT NULL CHECK (location_type BETWEEN 0 AND 4),
    parent_station INTEGER REFERENCES stops(stop_id) DEFERRABLE INITIALLY DEFERRED
);

"""Record one confirmed AMS AutoSpool booking in SQLite."""
import base64
import json
import sqlite3
import sys
from contextlib import closing

DATABASE = "file:/data/ams-autospool.sqlite?mode=rw"
SCHEMA = """
CREATE TABLE IF NOT EXISTS spool_bookings (
    fingerprint TEXT NOT NULL,
    spool_id INTEGER NOT NULL,
    recorded_at_utc TEXT NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%fZ', 'now')),
    print_name TEXT NOT NULL,
    print_result TEXT NOT NULL,
    filament TEXT NOT NULL,
    print_weight REAL NOT NULL,
    used_weight REAL NOT NULL,
    remaining_weight REAL,
    PRIMARY KEY (fingerprint, spool_id)
)
"""
INSERT_BOOKING = """
INSERT INTO spool_bookings (
    fingerprint, spool_id, print_name, print_result, filament,
    print_weight, used_weight, remaining_weight
)
VALUES (
    :fingerprint, :spool_id, :print_name, :print_result, :filament,
    :print_weight, :used_weight, :remaining_weight
)
ON CONFLICT (fingerprint, spool_id) DO NOTHING
"""


def record_booking(payload, database=DATABASE):
    if not isinstance(payload["fingerprint"], str) or not payload["fingerprint"]:
        raise ValueError("A print fingerprint is required")
    with closing(sqlite3.connect(database, uri=True, timeout=5)) as connection:
        with connection:
            connection.execute(SCHEMA)
            connection.execute(INSERT_BOOKING, payload)


if __name__ == "__main__":
    record_booking(json.loads(base64.b64decode(sys.argv[1], validate=True)))

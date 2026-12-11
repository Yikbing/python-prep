import json
import os
import sqlite3
from pathlib import Path

DATA = Path(os.environ.get('QUEUE_DATA_DIR', str(Path(__file__).resolve().parents[1] / 'var')))

def connect():
    DATA.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(DATA / 'jobs.sqlite3')
    conn.execute('CREATE TABLE IF NOT EXISTS jobs (id INTEGER PRIMARY KEY, payload TEXT NOT NULL, done INTEGER NOT NULL DEFAULT 0)')
    return conn

def publish(payload):
    with connect() as conn:
        result = conn.execute('INSERT INTO jobs(payload) VALUES (?)', (json.dumps(payload),))
        return result.lastrowid

def next_job():
    with connect() as conn:
        row = conn.execute('SELECT id, payload FROM jobs WHERE done=0 ORDER BY id LIMIT 1').fetchone()
    return (row[0], json.loads(row[1])) if row else None

def acknowledge(job_id):
    with connect() as conn:
        conn.execute('UPDATE jobs SET done=1 WHERE id=?', (job_id,))

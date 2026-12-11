import os
import sqlite3
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
DATA = Path(os.environ.get('BOOKSHOP_DATA_DIR', str(ROOT / 'var')))

def connect():
    DATA.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(DATA / 'books.sqlite3')
    conn.row_factory = sqlite3.Row
    return conn

def initialise():
    schema = (ROOT / 'migrations' / '001_books.sql').read_text(encoding='utf-8')
    with connect() as conn:
        conn.executescript(schema)

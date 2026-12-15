import argparse
import sqlite3
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
DB = ROOT / "practice.db"

def connect(path=DB):
    con = sqlite3.connect(path)
    con.execute("PRAGMA foreign_keys = ON")
    return con

def books_by_genre(con, genre):
    """Bind a value safely; never splice user input into SQL text."""
    return con.execute(
        "SELECT title FROM books WHERE genre = ? ORDER BY book_id",
        (genre,),
    ).fetchall()

def main():
    parser = argparse.ArgumentParser(description="Create or reset the named SQL practice database")
    parser.add_argument("--db", type=Path, default=DB, help=f"database file inside this folder (default: {DB.name})")
    parser.add_argument("--reset", action="store_true", help="replace tables in the named practice database")
    args = parser.parse_args()
    target_arg = args.db if args.db.is_absolute() else ROOT / args.db
    target = target_arg.resolve()
    if target.parent != ROOT.resolve():
        parser.error("--db must be a filename inside the sql-practice folder")
    if target.exists() and not args.reset:
        parser.error(f"{target.name} already exists; add --reset to replace this practice database")
    con = connect(target)
    try:
        con.executescript((ROOT / "schema.sql").read_text(encoding="utf-8"))
        con.executescript((ROOT / "seed.sql").read_text(encoding="utf-8"))
        con.commit()
        print("Nature books:", [row[0] for row in books_by_genre(con, "Nature")])
        sql_text = (ROOT / "queries.sql").read_text(encoding="utf-8")
        sql_text = "\n".join(line for line in sql_text.splitlines() if not line.lstrip().startswith("--"))
        for raw in sql_text.split(";"):
            statement = raw.strip()
            if statement:
                cur = con.execute(statement)
                if cur.description:
                    print([column[0] for column in cur.description])
                    for row in cur.fetchall(): print(tuple(row))
    finally:
        con.close()
    print(f"Ready: {target}")

if __name__ == "__main__":
    main()

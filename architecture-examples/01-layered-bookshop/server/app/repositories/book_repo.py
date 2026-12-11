from server.app.db.connection import connect

def all_books():
    with connect() as conn:
        rows = conn.execute('SELECT id, title, stock FROM books ORDER BY id').fetchall()
    return [dict(row) for row in rows]

CREATE TABLE IF NOT EXISTS books (
    id INTEGER PRIMARY KEY,
    title TEXT NOT NULL,
    stock INTEGER NOT NULL CHECK (stock >= 0)
);
INSERT OR IGNORE INTO books VALUES (7, 'Dune', 3);
INSERT OR IGNORE INTO books VALUES (8, 'Unavailable book', 0);

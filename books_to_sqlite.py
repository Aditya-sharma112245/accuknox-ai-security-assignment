import sqlite3
import requests

API_URL = "https://openlibrary.org/search.json"
DB_PATH = "books.db"


def fetch_books(query="computer security", limit=10):
    params = {"q": query, "limit": limit}
    resp = requests.get(API_URL, params=params, timeout=15)
    resp.raise_for_status()
    docs = resp.json().get("docs", [])

    books = []
    for item in docs:
        title = item.get("title", "Unknown Title")
        authors = item.get("author_name") or ["Unknown Author"]
        author = ", ".join(authors)
        year = item.get("first_publish_year")
        books.append((title, author, year))
    return books


def save_books(books, db_path=DB_PATH):
    with sqlite3.connect(db_path) as conn:
        cur = conn.cursor()
        cur.execute(
            """
            CREATE TABLE IF NOT EXISTS books (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                author TEXT NOT NULL,
                publication_year INTEGER,
                UNIQUE(title, author)
            )
            """
        )
        cur.executemany(
            """
            INSERT OR IGNORE INTO books (title, author, publication_year)
            VALUES (?, ?, ?)
            """,
            books,
        )
        conn.commit()


def display_books(db_path=DB_PATH):
    with sqlite3.connect(db_path) as conn:
        cur = conn.cursor()
        rows = cur.execute(
            "SELECT id, title, author, publication_year FROM books ORDER BY id"
        ).fetchall()

    print(f"{'ID':<4} {'Year':<6} {'Author':<30} {'Title'}")
    print("-" * 80)
    for row_id, title, author, year in rows:
        year_str = str(year) if year else "N/A"
        print(f"{row_id:<4} {year_str:<6} {author[:28]:<30} {title}")


if __name__ == "__main__":
    fetched = fetch_books()
    save_books(fetched)
    display_books()

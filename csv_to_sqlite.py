import csv
import sqlite3

CSV_PATH = "users.csv"
DB_PATH = "users.db"


def import_csv_to_sqlite(csv_path=CSV_PATH, db_path=DB_PATH):
    rows_to_insert = []
    with open(csv_path, mode="r", newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            name = (row.get("name") or "").strip()
            email = (row.get("email") or "").strip().lower()
            role = (row.get("role") or "user").strip()
            if not name or not email:
                continue
            rows_to_insert.append((name, email, role))

    with sqlite3.connect(db_path) as conn:
        cur = conn.cursor()
        cur.execute(
            """
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                email TEXT NOT NULL UNIQUE,
                role TEXT DEFAULT 'user'
            )
            """
        )
        cur.executemany(
            """
            INSERT OR IGNORE INTO users (name, email, role)
            VALUES (?, ?, ?)
            """,
            rows_to_insert,
        )
        conn.commit()
        return cur.execute("SELECT id, name, email, role FROM users ORDER BY id").fetchall()


if __name__ == "__main__":
    users = import_csv_to_sqlite()
    print(f"Total users in database: {len(users)}")
    for user_id, name, email, role in users:
        print(f"  {user_id}. {name} <{email}> [{role}]")

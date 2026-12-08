"""Inisialisasi database CatatanKu dengan data contoh."""

import hashlib
import os
import sqlite3

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATABASE = os.path.join(BASE_DIR, "app.db")
SCHEMA = os.path.join(BASE_DIR, "schema.sql")


def md5(value: str) -> str:
    return hashlib.md5(value.encode()).hexdigest()


def main() -> None:
    if os.path.exists(DATABASE):
        os.remove(DATABASE)

    connection = sqlite3.connect(DATABASE)
    with open(SCHEMA, encoding="utf-8") as handle:
        connection.executescript(handle.read())

    users = [
        ("admin", md5("admin123"), 1),
        ("budi", md5("password123"), 0),
        ("siti", md5("qwerty123"), 0),
    ]
    connection.executemany(
        "INSERT INTO users (username, password, is_admin) VALUES (?, ?, ?)", users
    )

    notes = [
        (1, "Rencana deploy staging", "Server staging: 10.10.10.5\nUser: deploy\nPassword: Sup3rS3cret!", 1),
        (1, "Checklist rilis", "1. Backup DB\n2. Deploy\n3. Smoke test", 1),
        (2, "Catatan kuliah", "Tugas KAMCLOUD: audit keamanan aplikasi staging.", 0),
        (2, "Resep nasi goreng", "Bawang, telur, nasi, kecap.", 0),
        (3, "Ide proyek", "Bikin aplikasi manajemen tugas.", 0),
    ]
    connection.executemany(
        "INSERT INTO notes (owner_id, title, content, is_private) VALUES (?, ?, ?, ?)",
        notes,
    )
    connection.commit()
    connection.close()

    uploads = os.path.join(BASE_DIR, "static", "uploads")
    os.makedirs(uploads, exist_ok=True)
    with open(os.path.join(uploads, "catatan-staging.txt"), "w", encoding="utf-8") as handle:
        handle.write("Dokumen contoh untuk fitur upload/download.\n")

    print("Database siap:", DATABASE)


if __name__ == "__main__":
    main()

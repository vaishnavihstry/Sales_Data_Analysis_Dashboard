
import sqlite3
import hashlib
import secrets

DB_PATH = "database/sales.db"


def create_users_table():
    conn = sqlite3.connect(DB_PATH)

    conn.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT UNIQUE NOT NULL,
            password_hash TEXT NOT NULL,
            salt TEXT NOT NULL
        )
    """)

    conn.commit()
    conn.close()


def hash_password(password, salt):
    return hashlib.pbkdf2_hmac(
        "sha256",
        password.encode(),
        salt.encode(),
        100000
    ).hex()


def register_user(name, email, password):
    salt = secrets.token_hex(16)
    password_hash = hash_password(password, salt)

    try:
        conn = sqlite3.connect(DB_PATH)

        conn.execute("""
            INSERT INTO users (name, email, password_hash, salt)
            VALUES (?, ?, ?, ?)
        """, (name, email, password_hash, salt))

        conn.commit()
        conn.close()
        return True

    except sqlite3.IntegrityError:
        return False


def login_user(email, password):
    conn = sqlite3.connect(DB_PATH)

    user = conn.execute("""
        SELECT name, password_hash, salt
        FROM users
        WHERE email = ?
    """, (email,)).fetchone()

    conn.close()

    if user:
        name, stored_hash, salt = user
        entered_hash = hash_password(password, salt)

        if secrets.compare_digest(entered_hash, stored_hash):
            return name

    return None

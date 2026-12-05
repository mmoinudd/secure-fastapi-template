import sqlite3
from pwdlib import PasswordHash
from .models import UserInDB, RegisterRequest
import logging

logger = logging.getLogger("app")

password_hash = PasswordHash.recommended()


def init_db():
    conn = sqlite3.connect('users.db')
    cursor = conn.cursor()
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            email TEXT,
            full_name TEXT,
            hashed_password TEXT NOT NULL,
            disabled BOOLEAN NOT NULL DEFAULT 0
        )
    ''')
    conn.commit()
    conn.close()

def get_password_hash(password):
    return password_hash.hash(password)

def get_user(username: str):
    with sqlite3.connect('users.db') as conn:
        cursor = conn.cursor()
        cursor.execute("SELECT username, email, full_name, hashed_password, disabled FROM users WHERE username = ?", (username,))
        row = cursor.fetchone()
        if row:
            return UserInDB(
                username=row[0],
                email=row[1],
                full_name=row[2],
                hashed_password=row[3],
                disabled=bool(row[4])
            )
    return None

def create_user(data: RegisterRequest):
    if get_user(data.username):
        raise ValueError("Username already registered")
    hashed_password = get_password_hash(data.password)
    with sqlite3.connect('users.db') as conn:
        cursor = conn.cursor()
        cursor.execute(
            "INSERT INTO users (username, hashed_password) VALUES (?, ?)",
            (data.username, hashed_password)
        )
        conn.commit()
    logger.info("User registered: %s", data.username)
    return {"username": data.username, "registered": True}
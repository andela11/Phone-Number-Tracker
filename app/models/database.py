# Gestion de la base de données
import sqlite3
from datetime import datetime
from pathlib import Path

DB_PATH = Path(__file__).parent.parent.parent / "data" / "database.db"

class Database:
    def __init__(self):
        self.conn = sqlite3.connect(DB_PATH)
        self._create_tables()

    def _create_tables(self):
        cursor = self.conn.cursor()
        cursor.execute("""
        CREATE TABLE IF NOT EXISTS searches (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            phone_number TEXT NOT NULL,
            country TEXT,
            operator TEXT,
            latitude REAL,
            longitude REAL,
            address TEXT,
            search_date DATETIME DEFAULT CURRENT_TIMESTAMP
        )
        """)
        self.conn.commit()

    def save_search(self, data):
        cursor = self.conn.cursor()
        cursor.execute("""
        INSERT INTO searches (phone_number, country, operator, latitude, longitude, address)
        VALUES (?, ?, ?, ?, ?, ?)
        """, (
            data['number'],
            data['location'],
            data['operator'],
            data['coordinates'][0],
            data['coordinates'][1],
            str(data['address'])
        ))
        self.conn.commit()

    def get_history(self, limit=10):
        cursor = self.conn.cursor()
        cursor.execute("""
        SELECT * FROM searches 
        ORDER BY search_date DESC 
        LIMIT ?
        """, (limit,))
        return cursor.fetchall()

    def __del__(self):
        self.conn.close()
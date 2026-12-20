import sqlite3
from datetime import datetime

DB_NAME = "currency.db"


def init_db():
    """Инициализация БД и создание таблицы курсов."""
    try:
        with sqlite3.connect(DB_NAME) as conn:
            cur = conn.cursor()
            cur.execute("""
                CREATE TABLE IF NOT EXISTS rates (
                    id INTEGER PRIMARY KEY,
                    currency TEXT,
                    rate REAL,
                    fetched_at TEXT
                )
            """)
            conn.commit()
    except sqlite3.Error as e:
        print(f"Ошибка инициализации БД: {e}")


def save_rate(id: int, target_currency: str, rate: float):
    """Сохранение или обновление курса валюты в БД."""
    try:
        data_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        with sqlite3.connect(DB_NAME) as conn:
            cur = conn.cursor()
            cur.execute("""
                INSERT INTO rates (id, currency, rate, fetched_at)
                VALUES (?, ?, ?, ?)
                ON CONFLICT(id) DO UPDATE SET
                currency = excluded.currency,
                rate = excluded.rate,
                fetched_at = excluded.fetched_at
            """, (id, target_currency, rate, data_str))
            conn.commit()
    except sqlite3.Error as e:
        print(f"Ошибка сохранения курса: {e}")


def get_saved_rate(target_currency: str) -> float:
    """Получение сохранённого курса по названию валюты."""
    try:
        with sqlite3.connect(DB_NAME) as conn:
            cur = conn.cursor()
            cur.execute("SELECT rate FROM rates WHERE currency = ?", (target_currency,))
            row = cur.fetchone()
            return float(row[0]) if row and row[0] is not None else 0.0
    except sqlite3.Error as e:
        print(f"Ошибка получения курса из БД: {e}")
        return 0.0

import sqlite3
from settings import logger

DB_NAME = 'housing.db'

def init_db():
    """Инициализация структуры БД при первом запуске."""
    with sqlite3.connect(DB_NAME) as conn:
        cursor = conn.cursor()
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS residents (
                phone TEXT PRIMARY KEY,
                name TEXT,
                flat_number TEXT,
                current_status TEXT DEFAULT 'pending',
                streak_count INTEGER DEFAULT 0,
                has_discount BOOLEAN DEFAULT 0,
                last_electricity INTEGER DEFAULT 0,
                last_water INTEGER DEFAULT 0
            )
        ''')
        conn.commit()
    logger.info("База данных проверена и готова к работе.")
# -*- coding: utf-8 -*-
"""
Скрипт для исправления базы данных
Добавляет недостающие таблицы и поля
"""

from database import Database
import sqlite3
import os

def fix_database():
    """Исправление структуры базы данных"""
    db_name = "secure_exchange.db"
    
    if not os.path.exists(db_name):
        print("База данных не найдена. Создаётся новая...")
        db = Database(db_name)
        print("✓ База данных создана")
        return
    
    print("Проверка и исправление базы данных...")
    conn = sqlite3.connect(db_name)
    cursor = conn.cursor()
    
    # Проверка таблицы messages
    cursor.execute("PRAGMA table_info(messages)")
    columns = [column[1] for column in cursor.fetchall()]
    
    if 'message_type' not in columns:
        print("Добавление поля message_type в таблицу messages...")
        try:
            cursor.execute("ALTER TABLE messages ADD COLUMN message_type TEXT DEFAULT 'text'")
            conn.commit()
            print("✓ Поле message_type добавлено")
        except Exception as e:
            print(f"⚠ Ошибка добавления поля: {e}")
    
    # Проверка таблицы files
    cursor.execute("""
        SELECT name FROM sqlite_master 
        WHERE type='table' AND name='files'
    """)
    
    if not cursor.fetchone():
        print("Создание таблицы files...")
        cursor.execute("""
            CREATE TABLE files (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                message_id INTEGER,
                sender_id INTEGER NOT NULL,
                recipient_id INTEGER NOT NULL,
                original_filename TEXT NOT NULL,
                encrypted_filename TEXT NOT NULL,
                file_size INTEGER NOT NULL,
                file_type TEXT,
                encrypted_key TEXT NOT NULL,
                signature TEXT,
                timestamp TEXT NOT NULL,
                FOREIGN KEY (sender_id) REFERENCES users (id),
                FOREIGN KEY (recipient_id) REFERENCES users (id),
                FOREIGN KEY (message_id) REFERENCES messages (id)
            )
        """)
        conn.commit()
        print("✓ Таблица files создана")
    else:
        print("✓ Таблица files уже существует")
    
    conn.close()
    print("\n✅ База данных исправлена!")

if __name__ == "__main__":
    try:
        fix_database()
        print("\nТеперь можно отправлять файлы!")
    except Exception as e:
        print(f"\n❌ Ошибка: {e}")
        import traceback
        traceback.print_exc()
    
    input("\nНажмите Enter для выхода...")


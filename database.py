# -*- coding: utf-8 -*-
"""
Модуль работы с базой данных пользователей
"""
import sqlite3
import hashlib
import os
from datetime import datetime


class Database:
    def __init__(self, db_name="secure_exchange.db"):
        """Инициализация подключения к БД"""
        self.db_name = db_name
        self.init_database()
    
    def init_database(self):
        """Создание таблиц базы данных"""
        conn = sqlite3.connect(self.db_name)
        cursor = conn.cursor()
        
        # Таблица пользователей
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT UNIQUE NOT NULL,
                password_hash TEXT NOT NULL,
                salt TEXT NOT NULL,
                public_key TEXT,
                private_key TEXT,
                created_at TEXT NOT NULL
            )
        """)
        
        # Таблица сообщений
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS messages (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                sender_id INTEGER NOT NULL,
                recipient_id INTEGER NOT NULL,
                encrypted_data TEXT NOT NULL,
                signature TEXT,
                timestamp TEXT NOT NULL,
                message_type TEXT DEFAULT 'text',
                FOREIGN KEY (sender_id) REFERENCES users (id),
                FOREIGN KEY (recipient_id) REFERENCES users (id)
            )
        """)
        
        # Проверка и добавление поля message_type, если его нет
        try:
            cursor.execute("PRAGMA table_info(messages)")
            columns = [column[1] for column in cursor.fetchall()]
            if 'message_type' not in columns:
                cursor.execute("ALTER TABLE messages ADD COLUMN message_type TEXT DEFAULT 'text'")
        except:
            pass
        
        # Таблица файлов
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS files (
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
        conn.close()
    
    def hash_password(self, password, salt=None):
        """Хеширование пароля с солью"""
        if salt is None:
            salt = os.urandom(32).hex()
        
        pwd_hash = hashlib.pbkdf2_hmac('sha256', 
                                        password.encode('utf-8'), 
                                        salt.encode('utf-8'), 
                                        100000)
        return pwd_hash.hex(), salt
    
    def register_user(self, username, password):
        """Регистрация нового пользователя"""
        try:
            conn = sqlite3.connect(self.db_name)
            cursor = conn.cursor()
            
            # Проверка существования пользователя
            cursor.execute("SELECT id FROM users WHERE username = ?", (username,))
            if cursor.fetchone():
                conn.close()
                return False, "Пользователь уже существует"
            
            # Хеширование пароля
            pwd_hash, salt = self.hash_password(password)
            
            # Вставка нового пользователя
            cursor.execute("""
                INSERT INTO users (username, password_hash, salt, created_at)
                VALUES (?, ?, ?, ?)
            """, (username, pwd_hash, salt, datetime.now().isoformat()))
            
            conn.commit()
            user_id = cursor.lastrowid
            conn.close()
            
            return True, user_id
            
        except Exception as e:
            return False, str(e)
    
    def authenticate_user(self, username, password):
        """Аутентификация пользователя"""
        try:
            conn = sqlite3.connect(self.db_name)
            cursor = conn.cursor()
            
            cursor.execute("""
                SELECT id, password_hash, salt FROM users WHERE username = ?
            """, (username,))
            
            result = cursor.fetchone()
            conn.close()
            
            if not result:
                return False, "Пользователь не найден"
            
            user_id, stored_hash, salt = result
            pwd_hash, _ = self.hash_password(password, salt)
            
            if pwd_hash == stored_hash:
                return True, user_id
            else:
                return False, "Неверный пароль"
                
        except Exception as e:
            return False, str(e)
    
    def get_user_info(self, user_id):
        """Получение информации о пользователе"""
        try:
            conn = sqlite3.connect(self.db_name)
            cursor = conn.cursor()
            
            cursor.execute("""
                SELECT id, username, public_key, private_key FROM users WHERE id = ?
            """, (user_id,))
            
            result = cursor.fetchone()
            conn.close()
            
            if result:
                return {
                    'id': result[0],
                    'username': result[1],
                    'public_key': result[2],
                    'private_key': result[3]
                }
            return None
            
        except Exception as e:
            print(f"Ошибка получения информации: {e}")
            return None
    
    def update_user_keys(self, user_id, public_key, private_key):
        """Обновление ключей пользователя"""
        try:
            conn = sqlite3.connect(self.db_name)
            cursor = conn.cursor()
            
            cursor.execute("""
                UPDATE users SET public_key = ?, private_key = ? WHERE id = ?
            """, (public_key, private_key, user_id))
            
            conn.commit()
            conn.close()
            return True
            
        except Exception as e:
            print(f"Ошибка обновления ключей: {e}")
            return False
    
    def get_all_users(self, except_user_id=None):
        """Получение списка всех пользователей"""
        try:
            conn = sqlite3.connect(self.db_name)
            cursor = conn.cursor()
            
            if except_user_id:
                cursor.execute("""
                    SELECT id, username FROM users WHERE id != ?
                """, (except_user_id,))
            else:
                cursor.execute("SELECT id, username FROM users")
            
            users = cursor.fetchall()
            conn.close()
            
            return [{'id': u[0], 'username': u[1]} for u in users]
            
        except Exception as e:
            print(f"Ошибка получения пользователей: {e}")
            return []
    
    def save_message(self, sender_id, recipient_id, encrypted_data, signature, message_type='text'):
        """Сохранение зашифрованного сообщения"""
        try:
            conn = sqlite3.connect(self.db_name)
            cursor = conn.cursor()
            
            cursor.execute("""
                INSERT INTO messages (sender_id, recipient_id, encrypted_data, signature, timestamp, message_type)
                VALUES (?, ?, ?, ?, ?, ?)
            """, (sender_id, recipient_id, encrypted_data, signature, datetime.now().isoformat(), message_type))
            
            message_id = cursor.lastrowid
            conn.commit()
            conn.close()
            return message_id
            
        except Exception as e:
            print(f"Ошибка сохранения сообщения: {e}")
            return None
    
    def save_file(self, message_id, sender_id, recipient_id, original_filename, 
                  encrypted_filename, file_size, file_type, encrypted_key, signature):
        """Сохранение информации о файле"""
        try:
            conn = sqlite3.connect(self.db_name)
            cursor = conn.cursor()
            
            # Убедимся, что таблица files существует
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS files (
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
            
            cursor.execute("""
                INSERT INTO files (message_id, sender_id, recipient_id, original_filename, 
                                 encrypted_filename, file_size, file_type, encrypted_key, 
                                 signature, timestamp)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (message_id, sender_id, recipient_id, original_filename, encrypted_filename,
                  file_size, file_type, encrypted_key, signature, datetime.now().isoformat()))
            
            file_id = cursor.lastrowid
            conn.commit()
            conn.close()
            return file_id
            
        except Exception as e:
            import traceback
            print(f"Ошибка сохранения файла: {e}")
            print(traceback.format_exc())
            return None
    
    def get_file_info(self, file_id):
        """Получение информации о файле"""
        try:
            conn = sqlite3.connect(self.db_name)
            cursor = conn.cursor()
            
            cursor.execute("""
                SELECT id, message_id, sender_id, recipient_id, original_filename,
                       encrypted_filename, file_size, file_type, encrypted_key, 
                       signature, timestamp
                FROM files WHERE id = ?
            """, (file_id,))
            
            result = cursor.fetchone()
            conn.close()
            
            if result:
                return {
                    'id': result[0],
                    'message_id': result[1],
                    'sender_id': result[2],
                    'recipient_id': result[3],
                    'original_filename': result[4],
                    'encrypted_filename': result[5],
                    'file_size': result[6],
                    'file_type': result[7],
                    'encrypted_key': result[8],
                    'signature': result[9],
                    'timestamp': result[10]
                }
            return None
            
        except Exception as e:
            print(f"Ошибка получения информации о файле: {e}")
            return None
    
    def get_user_files(self, user_id):
        """Получение всех файлов пользователя"""
        try:
            conn = sqlite3.connect(self.db_name)
            cursor = conn.cursor()
            
            cursor.execute("""
                SELECT f.id, f.message_id, u1.username, u2.username, f.original_filename,
                       f.encrypted_filename, f.file_size, f.file_type, f.timestamp,
                       f.sender_id, f.recipient_id, f.encrypted_key, f.signature
                FROM files f
                JOIN users u1 ON f.sender_id = u1.id
                JOIN users u2 ON f.recipient_id = u2.id
                WHERE f.sender_id = ? OR f.recipient_id = ?
                ORDER BY f.timestamp DESC
            """, (user_id, user_id))
            
            files = cursor.fetchall()
            conn.close()
            
            return [{
                'id': f[0],
                'message_id': f[1],
                'sender': f[2],
                'recipient': f[3],
                'original_filename': f[4],
                'encrypted_filename': f[5],
                'file_size': f[6],
                'file_type': f[7],
                'timestamp': f[8],
                'sender_id': f[9],
                'recipient_id': f[10],
                'encrypted_key': f[11],
                'signature': f[12]
            } for f in files]
            
        except Exception as e:
            print(f"Ошибка получения файлов: {e}")
            return []
    
    def get_user_messages(self, user_id):
        """Получение сообщений пользователя"""
        try:
            conn = sqlite3.connect(self.db_name)
            cursor = conn.cursor()
            
            cursor.execute("""
                SELECT m.id, u1.username, u2.username, m.encrypted_data, 
                       m.signature, m.timestamp, m.sender_id, m.recipient_id, m.message_type
                FROM messages m
                JOIN users u1 ON m.sender_id = u1.id
                JOIN users u2 ON m.recipient_id = u2.id
                WHERE m.sender_id = ? OR m.recipient_id = ?
                ORDER BY m.timestamp DESC
            """, (user_id, user_id))
            
            messages = cursor.fetchall()
            conn.close()
            
            return [{
                'id': m[0],
                'sender': m[1],
                'recipient': m[2],
                'encrypted_data': m[3],
                'signature': m[4],
                'timestamp': m[5],
                'sender_id': m[6],
                'recipient_id': m[7],
                'message_type': m[8]
            } for m in messages]
            
        except Exception as e:
            print(f"Ошибка получения сообщений: {e}")
            return []



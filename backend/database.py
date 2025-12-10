import sqlite3
from datetime import datetime
from config import DATABASE_PATH

class DatabaseManager:
    
    def __init__(self, db_path=None):
        self.db_path = db_path or DATABASE_PATH
        self.conn = None
        self.cursor = None
        self.connect()
    
    def connect(self):
        self.conn = sqlite3.connect(self.db_path)
        self.cursor = self.conn.cursor()
        self.init_tables()
    
    def init_tables(self):
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS documents (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT UNIQUE,
                content TEXT,
                created_at TIMESTAMP,
                updated_at TIMESTAMP
            )
        ''')
        
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS word_stats (
                word TEXT PRIMARY KEY,
                frequency INTEGER DEFAULT 0,
                last_used TIMESTAMP,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        self.cursor.execute('''
            CREATE INDEX IF NOT EXISTS idx_frequency 
            ON word_stats(frequency DESC)
        ''')
        
        self.conn.commit()
    
    def save_document(self, title, content):
        try:
            now = datetime.now()
            self.cursor.execute('''
                INSERT OR REPLACE INTO documents 
                (title, content, created_at, updated_at)
                VALUES (?, ?, COALESCE((SELECT created_at FROM documents WHERE title = ?), ?), ?)
            ''', (title, content, title, now, now))
            self.conn.commit()
            return True
        except Exception as e:
            print(f"Ошибка сохранения документа: {e}")
            return False
    
    def load_document(self, title):
        try:
            self.cursor.execute(
                "SELECT content FROM documents WHERE title = ?", 
                (title,)
            )
            result = self.cursor.fetchone()
            return result[0] if result else None
        except Exception as e:
            print(f"Ошибка загрузки документа: {e}")
            return None
    
    def get_all_documents(self):
        try:
            self.cursor.execute(
                "SELECT title, updated_at FROM documents ORDER BY updated_at DESC"
            )
            return self.cursor.fetchall()
        except Exception as e:
            print(f"Ошибка получения документов: {e}")
            return []
    
    def update_word_stats(self, word, frequency_delta=1):
        try:
            word = word.lower()
            now = datetime.now()
            
            self.cursor.execute(
                "SELECT frequency FROM word_stats WHERE word = ?", 
                (word,)
            )
            result = self.cursor.fetchone()
            
            if result:
                new_frequency = result[0] + frequency_delta
                self.cursor.execute('''
                    UPDATE word_stats 
                    SET frequency = ?, last_used = ?
                    WHERE word = ?
                ''', (new_frequency, now, word))
            else:
                self.cursor.execute('''
                    INSERT INTO word_stats (word, frequency, last_used)
                    VALUES (?, ?, ?)
                ''', (word, frequency_delta, now))
            
            self.conn.commit()
            return True
        except Exception as e:
            print(f"Ошибка обновления статистики слова: {e}")
            return False
    
    def get_word_stats(self, word=None):
        try:
            if word:
                self.cursor.execute(
                    "SELECT word, frequency, last_used FROM word_stats WHERE word = ?",
                    (word.lower(),)
                )
                return self.cursor.fetchone()
            else:
                self.cursor.execute(
                    "SELECT word, frequency FROM word_stats ORDER BY frequency DESC"
                )
                return self.cursor.fetchall()
        except Exception as e:
            print(f"Ошибка получения статистики: {e}")
            return []
    
    def get_top_words(self, limit=10):
        try:
            self.cursor.execute('''
                SELECT word, frequency 
                FROM word_stats 
                ORDER BY frequency DESC 
                LIMIT ?
            ''', (limit,))
            return self.cursor.fetchall()
        except Exception as e:
            print(f"Ошибка получения топ-слов: {e}")
            return []
    
    def clear_word_stats(self):
        try:
            self.cursor.execute("DELETE FROM word_stats")
            self.conn.commit()
            return True
        except Exception as e:
            print(f"Ошибка очистки статистики: {e}")
            return False
    
    def close(self):
        if self.conn:
            self.conn.close()
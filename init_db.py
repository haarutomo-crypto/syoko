import sqlite3
import os

DATABASE = 'books.db'

def init_db():
    if os.path.exists(DATABASE):
        os.remove(DATABASE)

    conn = sqlite3.connect(DATABASE)
    cursor = conn.cursor()

    cursor.execute('''
        CREATE TABLE books (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            author TEXT,
            status TEXT DEFAULT 'unread'
        )
    ''')

    # Insert some dummy data
    cursor.execute('''
        INSERT INTO books (title, author, status) VALUES
        ('吾輩は猫である', '夏目漱石', 'read'),
        ('こころ', '夏目漱石', 'unread'),
        ('銀河鉄道の夜', '宮沢賢治', 'reading')
    ''')

    conn.commit()
    conn.close()

    print(f"Database {DATABASE} initialized successfully.")

if __name__ == '__main__':
    init_db()

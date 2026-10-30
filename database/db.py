import sqlite3

connection = sqlite3.connect("techdigest.db")

cursor = connection.cursor()

# TABLE CREATION

cursor.execute("""
    CREATE TABLE IF NOT EXISTS articles (
    id INTEGER PRIMARY KEY,
    title TEXT NOT NULL,
    url TEXT NOT NULL UNIQUE
    )
""")

connection.commit()

connection.close()
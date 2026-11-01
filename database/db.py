import sqlite3

def init_db():
    with sqlite3.connect("techdigest.db") as connection:
        cursor = connection.cursor()

        # TABLE CREATION
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS articles (
            id INTEGER PRIMARY KEY,
            title TEXT NOT NULL,
            description TEXT,
            summary TEXT,
            category TEXT,
            url TEXT NOT NULL UNIQUE,
            score REAL, 
            published_at TEXT,
            created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
            embedding TEXT
            )
        """)

def insert_article(article):
     with sqlite3.connect("techdigest.db") as connection:
            cursor = connection.cursor()
    
            # TABLE CREATION
            cursor.execute("INSERT INTO techdigest.db VALUES (?,?,?,?,?,?,?,?,?,?)", (article.title, 
                                                                                      article.description, 
                                                                                      article.summary, 
                                                                                      article.category,
                                                                                      article.url, 
                                                                                      article.score, 
                                                                                      article.published_at, 
                                                                                      article.created_at, 
                                                                                      article.embedding))

    
import sqlite3
from contextlib import closing

def init_db(db_path="data/techdigest.db"):
    with closing(sqlite3.connect(db_path)) as connection:
        with connection:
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

def insert_article(article, db_path="data/techdigest.db"):
     with closing(sqlite3.connect(db_path)) as connection:
            with connection:
                cursor = connection.cursor()
        
                # TABLE CREATION
                cursor.execute("""INSERT OR IGNORE INTO articles (title, 
                            description, 
                            summary, 
                            category, 
                            url, 
                            score, 
                            published_at, 
                            embedding
                            ) 
                                VALUES (?,?,?,?,?,?,?,?)""", (
                                    article.title, 
                                    article.description, 
                                    article.summary, 
                                    article.category,
                                    article.url, 
                                    article.score, 
                                    article.published_at,  
                                    article.embedding
                                    ))
                return cursor.rowcount

    
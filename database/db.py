import sqlite3
from contextlib import closing

def init_db(db_path="data/techdigest.db"):
    with closing(sqlite3.connect(db_path)) as connection:
        with connection:
            cursor = connection.cursor()

            cursor.execute("""
                CREATE TABLE IF NOT EXISTS articles (
                id INTEGER PRIMARY KEY,
                title TEXT NOT NULL,
                description TEXT,
                summary TEXT,
                status TEXT NOT NULL DEFAULT 'PENDING' CHECK (status IN ('PENDING', 'COMPLETED', 'FAILED')),
                category TEXT,
                url TEXT NOT NULL UNIQUE,
                score REAL, 
                published_at TEXT,
                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
                updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
                embedding TEXT
                )
            """)

def insert_article(article, db_path="data/techdigest.db"):
     with closing(sqlite3.connect(db_path)) as connection:
            with connection:
                cursor = connection.cursor()
    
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

def get_existing_urls(db_path="data/techdigest.db"):
    with closing(sqlite3.connect(db_path)) as connection:
        with connection:
            cursor = connection.cursor()
            cursor.execute("SELECT url FROM articles")
            existing_urls = {row[0] for row in cursor.fetchall()}
    return existing_urls

def get_new_articles(articles, db_path="data/techdigest.db"):
    existing_urls = get_existing_urls(db_path)
    new_articles = [article for article in articles if article.url not in existing_urls]
    return new_articles

def get_pending_article(db_path="data/techdigest.db"):
    with closing(sqlite3.connect(db_path)) as connection:
            with connection:
                cursor = connection.cursor()
                cursor.execute("SELECT status FROM articles WHERE status = 'PENDING'")
                article_pending_status = cursor.fetchall()
                for status in article_pending_status:
                    if status[0] == 'PENDING':
                        return True

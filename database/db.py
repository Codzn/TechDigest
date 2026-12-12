import sqlite3
from contextlib import closing
from model.Article import Article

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
                embedding TEXT,
                importance TEXT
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

def get_recent_titles(days=21, db_path="data/techdigest.db"):
    """
    Titres des articles enregistrés ces derniers jours.
    Sert à ne pas renvoyer un sujet déjà traité les semaines précédentes.
    """
    with closing(sqlite3.connect(db_path)) as connection:
        with connection:
            cursor = connection.cursor()
            cursor.execute(
                "SELECT title FROM articles WHERE created_at >= datetime('now', ?)",
                (f"-{int(days)} days",)
            )
            return [row[0] for row in cursor.fetchall()]

def get_new_articles(articles, db_path="data/techdigest.db"):
    existing_urls = get_existing_urls(db_path)
    new_articles = [article for article in articles if article.url not in existing_urls]
    return new_articles

def get_articles_to_process(db_path="data/techdigest.db", limit=4):
    with closing(sqlite3.connect(db_path)) as connection:
            with connection:
                cursor = connection.cursor()
                cursor.execute("SELECT title, description, summary, status, category, url, score, published_at, embedding FROM articles WHERE status in ('PENDING', 'FAILED') ORDER BY score DESC LIMIT ?", (limit,))
                rows = cursor.fetchall()
                pending_articles = []
                for row in rows:
                    article = Article(
                        title=row[0],
                        description=row[1],
                        summary=row[2],
                        status=row[3],
                        category=row[4],
                        url=row[5],
                        score=row[6],
                        published_at=row[7],
                        embedding=row[8]
                    )
                    pending_articles.append(article)
    return pending_articles

def update_article_status(url, status, db_path="data/techdigest.db"):
    with closing(sqlite3.connect(db_path)) as connection:
        with connection:
            cursor = connection.cursor()
            cursor.execute("UPDATE articles SET status = ?, Updated_at = CURRENT_TIMESTAMP WHERE url = ?", (status, url)) # Update the updated_at timestamp to the current time because he don't change automatically when we update the status
            return cursor.rowcount # Returns the number of rows updated

def mark_article_as_failed(url, db_path="data/techdigest.db"):
    return update_article_status(url, "FAILED", db_path)

def save_article_summary(url, summary, category, importance, db_path = "data/techdigest.db"):
    with closing(sqlite3.connect(db_path)) as connection: 
        with connection:
            cursor = connection.cursor()
            cursor.execute(
                "UPDATE articles SET summary = ?, category = ?, importance = ?, " \
                "status = 'COMPLETED'," \
                "updated_at = CURRENT_TIMESTAMP " \
                "WHERE url = ?", (summary, category, importance, url)
            )
            return cursor.rowcount
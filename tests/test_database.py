import sqlite3
from database.db import init_db, insert_article
from model.Article import Article

def test_insert_article(tmp_path):

    # Créer le chemin de la bas temporaire

    db_path = tmp_path / "data/test_techdigest.db"

    # Initialiser la base de données
    init_db(db_path)

    # Créer un objet Article

    article = Article(
        title="Test Article",
        url="https://example.com/test-article",
        description="This is a test article."
    )

    # Insérer l'article dans la base de données
    result = insert_article(article, db_path)

    assert result == 1, "L'article n'a pas été inséré correctement dans la base de données."

    with sqlite3.connect(db_path) as connection:
        cursor = connection.cursor()
        cursor.execute("SELECT title, created_at FROM articles WHERE url=?", (article.url,))
        fetched_article = cursor.fetchone()

    assert fetched_article is not None, "L'article n'a pas été trouvé dans la base de données."
    assert fetched_article[0] == article.title, "Le titre de l'article récupéré ne correspond pas."
    assert fetched_article[1] is not None, "La date de création de l'article n'a pas été définie."
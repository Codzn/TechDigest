import sqlite3
from database.db import init_db, insert_article
from model.Article import Article

def test_insert_article(tmp_path):

    # Créer le chemin de la base temporaire

    db_path = tmp_path / "test_techdigest.db"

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

def test_insert_duplicate_article(tmp_path):
    db_path = tmp_path / "test_techdigest.db"
    init_db(db_path)

    article = Article(
        title="Test Article",
        url="https://example.com/test-article",
        description="This is a test article."
    )

    # Insérer l'article pour la première fois
    result_first_insert = insert_article(article, db_path)
    assert result_first_insert == 1, "L'article n'a pas été inséré correctement dans la base de données."

    # Tenter d'insérer le même article à nouveau
    result_second_insert = insert_article(article, db_path)
    assert result_second_insert == 0, "L'article dupliqué a été inséré alors qu'il ne devrait pas l'être."
    with sqlite3.connect(db_path) as connection:
        cursor = connection.cursor()
        cursor.execute("SELECT COUNT(*) FROM articles WHERE url=?", (article.url,))
        count = cursor.fetchone()[0]
    assert count == 1, "Il y a plus d'un article avec la même URL"
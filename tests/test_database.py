import sqlite3
from contextlib import closing
from database.db import *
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

def test_get_new_articles(tmp_path):
    db_path = tmp_path / "test_techdigest.db"
    init_db(db_path)

    article1 = Article(
        title="Test Article 1",
        url="https://example.com/test-article-1",
        description="This is the first test article."
    )

    article2 = Article(
        title="Test Article 2",
        url="https://example.com/test-article-2",
        description="This is the second test article."
    )

    # Insérer le premier article dans la base de données
    insert_article(article1, db_path)

    # Créer une liste d'articles à vérifier
    articles_to_check = [article1, article2]

    # Récupérer les nouveaux articles
    new_articles = get_new_articles(articles_to_check, db_path)

    assert len(new_articles) == 1, "Le nombre de nouveaux articles récupérés est incorrect."
    assert new_articles[0].url == article2.url, "L'article récupéré n'est pas le bon."

def test_new_article_has_pending_status(tmp_path):
    db_path = tmp_path / "test_techdigest.db"
    init_db(db_path)

    article = Article(
        title="Test Article",
        url="https://example.com/test-article",
        description="This is a test article."
    )

    # Insérer l'article dans la base de données
    insert_article(article, db_path)

    with sqlite3.connect(db_path) as connection:
        cursor = connection.cursor()
        cursor.execute("SELECT status FROM articles WHERE url=?", (article.url,))
        fetched_status = cursor.fetchone()[0]


    assert fetched_status != None
    assert fetched_status == "PENDING", "Le statut de l'article inséré n'est pas 'PENDING'."

def test_get_pending_article(tmp_path):
    db_path = tmp_path / "test_techdigest.db"
    init_db(db_path)

    article = Article(
        title="Test Article",
        url="https://example.com/test-article",
        description="This is a test article."
    )

    # Insérer l'article dans la base de données
    insert_article(article, db_path)

    # Récupérer l'article en attente
    pending_articles = get_articles_to_process(db_path)

    assert len(pending_articles) == 1, "Le nombre d'articles en attente récupérés est incorrect."
    assert pending_articles[0].url == article.url, "L'article en attente récupéré n'est pas le bon."
    assert isinstance(pending_articles[0], Article), "L'article récupéré n'est pas une instance de la classe Article."

def test_update_article(tmp_path):
    db_path = tmp_path / "test_techdigest.db"
    init_db(db_path)

    article = Article(
            title="Test Article",
            url="https://example.com/test-article",
            description="This is a test article."
        )

    insert_article(article, db_path)

    update_article = update_article_status(article.url, "COMPLETED", db_path)

    assert update_article == 1, "Le nombre d'articles update est incorrect"

    with closing(sqlite3.connect(db_path)) as connection:
        cursor = connection.cursor()
        cursor.execute(
            "SELECT status FROM articles WHERE url = ?", (article.url, )
        )
        result = cursor.fetchone()

        status = result[0]

    assert status == "COMPLETED", "Le status n'as pas été bien modifié"

def test_save_article_summary(tmp_path):
    db_path = tmp_path / "test_techdigest.db"
    init_db(db_path)

    article = Article(
                title="Test Article",
                url="https://example.com/test-article",
                description="This is a test article.",
                status="PENDING"
            )

    insert_article(article, db_path)

    article.summary = "This is the resume of this article"
    article.category = "Test Category"
    article.importance = "High"

    save_article_summary(article.url, article.summary, article.category, article.importance, db_path)

    with closing(sqlite3.connect(db_path)) as connection:
        with connection :
            cursor = connection.cursor()
            cursor.execute(
                "SELECT summary, category, importance, status FROM articles " \
                "WHERE url = ?" , (article.url,)
            )
            result = cursor.fetchone()

        assert result is not None, "Aucun article trouvé avec l'URL spécifiée."
        assert result[0] == article.summary
        assert result[1] == article.category
        assert result[2] == article.importance

def test_mark_article_as_failed(tmp_path):
    db_path = tmp_path / "test_techDigest.db"
    init_db(db_path)

    article = Article(
                    title="Test Article",
                    url="https://example.com/test-article",
                    description="This is a test article.",
                    status="PENDING"
                )
    insert_article(article, db_path)

    mark_article_as_failed(article.url, db_path)

    with closing(sqlite3.connect(db_path)) as connection:
        with connection:
            cursor = connection.cursor()
            cursor.execute(
                "SELECT status FROM articles WHERE url = ?" , (article.url, )
            )

            status = cursor.fetchone()

    assert status[0] == "FAILED" , "The article was not marked correctly as failed"

def test_get_article_to_process_limit(tmp_path):
    db_path = tmp_path / "test_techDigest.db"
    init_db(db_path)

    article0 = Article(
                        title="Test A",
                        url="https://example.com/test-a",
                        description="This is a test article.",
                        status="PENDING",
                        score=1
                    )

    article1 = Article(
                        title="Test B",
                        url="https://example.com/test-b",
                        description="This is a test.",
                        status="PENDING",
                        score=2
                    )

    article2 = Article(
                        title="Test C",
                        url="https://example.com/test-c",
                        description="Tzevezv.",
                        status="PENDING",
                        score=0
                    )
    article3 = Article(
                        title="TEST D",
                        url="https://example.com/test-d",
                        description="This is aQQQCQ.",
                        status="PENDING",
                        score=4
                    )
    article4 = Article(
                        title="TEST E",
                        url="https://example.com/test-e",
                        description="This evjz.",
                        status="PENDING",
                        score=2
                    )
    article5 = Article(
                        title="TEST F",
                        url="https://example.com/test-f",
                        description="FKEVZK.",
                        status="PENDING",
                        score= 5
                    )
    article6 = Article(
                        title="TEST G",
                        url="https://example.com/test-g",
                        description="TVZVEZEZ.",
                        status="PENDING",
                        score=6
                    )
    articles = []
    articles.extend([article0, article1, article2, article3, article4, article5, article6])

    for article in articles:
        insert_article(article, db_path)

    pending_article = get_articles_to_process(db_path)

    assert len(pending_article) == 4

    
    






    






from model.Article import Article
from unittest.mock import patch, Mock
from ia.summarizer import summarize_article
import pytest

def test_summarize_article(monkeypatch):

    monkeypatch.setenv("CLE_GEMINI", "fake_api_key")

    # Créez un article de test
    article = Article(
        title="L'IA dans les entreprises",
        url="https://example.com/article",
        description="Une entreprise adopte une nouvelle solution d'IA."
    )

    fake_response = Mock()
    fake_response.text = (
        '{"summary": "Une entreprise adopte une solution d\'IA.",'
        '"category": "Intelligence artificielle",'
        '"importance": "Élevée"}'
    )

    # Patch the requests.get method to return the fake response
    with patch("ia.summarizer.genai.Client") as mock_client: # Replace the real gemini with a mock

        fake_client = mock_client.return_value 
        fake_client.models.generate_content.return_value = fake_response # Gemini will return the fake response when generate_content is called

        result = summarize_article(article)

        # Assert the expected values
    assert result is article
    assert result.summary == "Une entreprise adopte une solution d'IA."
    assert result.category == "Intelligence artificielle"
    assert result.importance == "Élevée"
    assert (
    mock_client.return_value.models.generate_content.return_value
    is fake_response
)

# mock_client.return_value.models.generate_content.assert_called_once()

def test_summarize_article_continue_after_failure(monkeypatch):
    monkeypatch.setenv("CLE_GEMINI", "fake_api_key")
   
    # Créez un article de test
    article = Article(
        title="L'IA dans les entreprises",
        url="https://example.com/article",
        description="Une entreprise adopte une nouvelle solution d'IA."
    )

    fake_response = Mock()
    fake_response.text = (
        '{"summary": "Une entreprise adopte une solution d\'IA.",'
        '"category": "Intelligence artificielle",'
        '"importance": "Élevée"}'
    )

    # Patch the requests.get method to return the fake response
    with patch("ia.summarizer.genai.Client") as mock_client,\
    patch("ia.summarizer.time.sleep"):
        
        generate_content = (
            mock_client.return_value.models.generate_content
        )

        generate_content.side_effect = [              # Simulate multiple failures before success
            Exception("Erreur serveur 503"),
            Exception("Erreur serveur 503"),
            fake_response
            ]
        
        result = summarize_article(article)

        assert result is article
        assert result.summary == "Une entreprise adopte une solution d'IA."
        assert result.category == "Intelligence artificielle"
        assert result.importance == "Élevée"

def test_summarize_article_failure(monkeypatch):

    monkeypatch.setenv("CLE_GEMINI", "fake_api_key")
   
    # Créez un article de test
    article = Article(
        title="L'IA dans les entreprises",
        url="https://example.com/article",
        description="Une entreprise adopte une nouvelle solution d'IA."
    )

    fake_response = Mock()
    fake_response.text = (
        '{"summary": "Une entreprise adopte une solution d\'IA.",'
        '"category": "Intelligence artificielle",'
        '"importance": "Élevée"}'
    )

    # Patch the requests.get method to return the fake response
    with patch("ia.summarizer.genai.Client") as mock_client,\
    patch("ia.summarizer.time.sleep"):
        
        generate_content = (
            mock_client.return_value.models.generate_content
        )

        generate_content.side_effect = [              # Simulate multiple failures before success
            Exception("Erreur serveur 503"),
            Exception("Erreur serveur 503"),
            Exception("Erreur serveur 503"),
            ]
        
    with pytest.raises(Exception) as excinfo:
        summarize_article(article)

def test_summarize_article_stops_on_quota_exceeded(monkeypatch):

    monkeypatch.setenv("CLE_GEMINI", "fake-api-key")

    article = Article(
        title="Article réussi",
        url="https://example.com/success"
    )

    fake_response = Mock()
    fake_response.text = (
        '{"summary": "Résumé valide", '
        '"category": "IA", '
        '"importance": "Élevée"}'
    )

    with patch("ia.summarizer.genai.Client") as mock_client:
        generate_content = (
            mock_client.return_value.models.generate_content
        )

        generate_content.side_effect = [
            fake_response,
            Exception("429 RESOURCE_EXHAUSTED: Quota exceeded")
        ]

    with pytest.raises(RuntimeError) as excinfo:
        summarize_article(article)

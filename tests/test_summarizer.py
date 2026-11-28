from model.Article import Article
from unittest.mock import patch, Mock
from ia.summarizer import summarize_article, MAX_RETRIES
import pytest
from exceptions import ExceededQuotaError, SummarizationError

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

    # Patch the Gemini method to return the fake response
    with patch("ia.summarizer.genai.Client") as mock_client: # Replace the real gemini with a mock

        fake_client = mock_client.return_value 
        fake_client.models.generate_content.return_value = fake_response # Gemini will return the fake response when generate_content is called

        result = summarize_article(article)

        # Assert the expected values
    assert result is article
    assert result.summary == "Une entreprise adopte une solution d'IA."
    assert result.category == "Intelligence artificielle"
    assert result.importance == "Élevée"

    mock_client.return_value.models.generate_content.assert_called_once() # Check that the generate_content method was called exactly once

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
        assert mock_client.return_value.models.generate_content.call_count == 3  # Check that the generate_content method was called 3 times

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
        
        
        with pytest.raises(SummarizationError):
            summarize_article(article)

        assert mock_client.return_value.models.generate_content.call_count == MAX_RETRIES  # Check that the generate_content method was called 3 times

def test_summarize_article_stops_on_quota_exceeded(monkeypatch):

    monkeypatch.setenv("CLE_GEMINI", "fake-api-key")

    article = Article(
        title="Article réussi",
        url="https://example.com/success"
    )

    with patch("ia.summarizer.genai.Client") as mock_client:
        generate_content = (
            mock_client.return_value.models.generate_content
        )

        generate_content.side_effect = [
            Exception("429 RESOURCE_EXHAUSTED: Quota exceeded")
        ]

        with pytest.raises(ExceededQuotaError):
            summarize_article(article)

        mock_client.return_value.models.generate_content.assert_called_once()  # Check that the generate_content method was called exactly once
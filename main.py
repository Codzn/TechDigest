from collectors.news_collector import get_news
from database.db import insert_article, get_articles_to_process, save_article_summary, mark_article_as_failed
from mail.email_generator import generate_email
from mail.send_newsletter import send_newsletter
from model.Article import Article
from processors.deduplicate import remove_duplicates
from processors.filtrage import filter_news, articles_sorted_by_score
from ia.summarizer import summarize_article
import logging
from database.db import init_db
from exceptions import SummarizationError, ExceededQuotaError


logging.basicConfig(level=logging.INFO,
                    format='%(asctime)s - %(levelname)s - %(message)s',
                    handlers=[logging.FileHandler("techdigest.log"), 
                              logging.StreamHandler()]
                    )

def main():
    """
    Fonction principale qui orchestre le processus de collecte, filtrage, déduplication, résumé et envoi d'articles.
    """
    try:
        news = get_news()
        if not news["articles"]:
            logging.error("No news articles found.")
            return
        
        logging.info(f"Fetched {len(news['articles'])} articles.")

        print(news)
        
        cleaned_news = filter_news(news)
        if not cleaned_news:
            logging.warning("No articles left after filtering.")
            return
        
        sorted_news = articles_sorted_by_score(cleaned_news)
        unique_articles = remove_duplicates(sorted_news)
        
        if not unique_articles:
            logging.warning("No unique articles found after deduplication.")
            return
        
        # Insertion des articles uniques dans la base de données
        for article in unique_articles:
                    logging.info(f"Article Title: {article.title}, Score: {article.score}, URL: {article.url}")
                    insert_article(article)
                    logging.info(f"Inserted article into database: {article.title}")

        article_to_process = get_articles_to_process()
        summarized_articles = []

        for article in article_to_process:
            logging.info(f"Processing article: {article.title}, URL: {article.url}")
            try:
                summarize_one_article = summarize_article(article)
                summarized_articles.append(summarize_one_article)
                save_article_summary(summarize_one_article.url, summarize_one_article.summary, summarize_one_article.category, summarize_one_article.importance)
            except SummarizationError as e:
                logging.error(f"Error occurred while summarizing article: {article.title}, Error: {e}")
                mark_article_as_failed(article.url)
            except ExceededQuotaError as e:
                logging.error(f"Quota exceeded while processing article: {article.title}, Error: {e}")
                break

        if len(summarized_articles) == 0:
             logging.info("No article to summarize")
             return 0 
        
        html_content = generate_email(summarized_articles)
        if not html_content:
            logging.error("Failed to generate email content.")
            raise RuntimeError("Failed to generate email content.")
        send_newsletter(html_content)
        logging.info("Pipeline TechDigest completed.")
    except Exception:
        logging.exception("An error occurred during the TechDigest pipeline.")
        raise

if __name__ == "__main__":
    init_db()
    print("Database initialized successfully")
    main()





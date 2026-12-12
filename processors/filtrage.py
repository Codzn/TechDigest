from model.Article import Article
import logging
import re

SCORE_THRESHOLD = 4  # An article is kept when its score is strictly above this value

SI_KEYWORDS = {"artificial intelligence" : 1, "machine learning" : 1, "deep learning" : 2, "neural networks" : 2, "natural language processing" : 2, "computer vision" : 2, "robotics" : 1, "automation" : 2, "data science" : 2, "big data" : 2, "cloud computing" : 1, "edge computing" : 2, "quantum computing" : 2, "cybersecurity" : 2,  "ai in finance" : 2, "plm" : 3, "erp" : 3, "crm" : 3, "manufacturing execution systems" : 1, "digital twin" : 3, "industry 4.0" : 3, "smart factory" : 2, "iot in manufacturing" : 2, "predictive maintenance" : 3, "SAP" : 2, "microsoft dynamics" : 3, "oracle" : 3, "salesforce" : 2, "siemens" : 2, "autodesk" : 2, "pdm" : 3, "cad" : 2, "plm software" : 3, "erp software" : 3, "crm software" : 3, "dassault systemes" : 2, "industrial IoT": 2, "vulnerability": 2, "OpenAI": 2, "ChatGPT": 2, "IA": 1, "intelligence artificielle": 1 ,"système d'information": 3 , "transformation numérique": 1, "transformation digitale": 2, "jumeau numérique": 2, "cloud": 1, "data analytics": 2, "supply chain": 2, "Claude": 2, "system" : 1, "manufacturing execution system": 1}

def clean_text(text):
    """ 
    Récupère : Un texte brut.
    Retour : Le texte nettoyé en supprimant les caractères spéciaux et les espaces inutiles.
    """
    if text is None:
        return ""
    # Supprimer les caractères spéciaux et les espaces inutiles
    cleaned_text = re.sub(r'[\n\r\-]+', ' ', text)
    cleaned_final = cleaned_text.lower().strip()
    return cleaned_final

def calculate_score(title, description):
    score = 0
    bonus_points = 3
    keyword_count = 0
    for keyword, points in SI_KEYWORDS.items():
        pattern = re.compile(r'\b' + re.escape(keyword) + r'\b', re.IGNORECASE)

        if re.search(pattern, title):
            score += points * 2 # Les mots-clés dans le titre ont un poids double
            keyword_count += 1

        if re.search(pattern, description):
            score += points

    if keyword_count >= 2:
        score += bonus_points  # Ajouter des points bonus si au moins deux mots-clés sont trouvés dans le titre

    return score

def filter_news(data):
    """
    Récupère les articles renvoyés par l'API.

    Retour : Les articles filtrés dans une liste en fonction des mots-clés définis dans SI_KEYWORDS.
    """
    filtered_news = []
    try:
        articles = data["articles"]
        for article in articles:
            title = clean_text(article["title"])
            description = clean_text(article["description"])
            if not title or not description or not article.get("url"):
                continue
            score = calculate_score(title, description)
            if score > SCORE_THRESHOLD:   # Seuil de score pour inclure l'article dans les résultats filtrés
                filtered_news.append(Article(
                    title=article["title"].strip(),  # titre d'origine : plus lisible et nécessaire au dédoublonnage
                    description=article["description"].strip(),
                    score=score,
                    url=article["url"],
                    published_at=article["publishedAt"]
                ))
    except KeyError:
        logging.error("Error: Invalid data format")
    return filtered_news


def articles_sorted_by_score(filtered_news):
    """
    Récupère : Un dictionnaire d'articles filtrés.
    Retour : Une liste d'articles triés par score décroissant.
    """
    return sorted(filtered_news, key=lambda x: (x.score or 0), reverse=True)
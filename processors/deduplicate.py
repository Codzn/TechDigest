import re
import unicodedata

# Mots trop courants pour dire si deux articles parlent du même sujet.
STOPWORDS = {
    # Français
    "le", "la", "les", "l", "un", "une", "des", "du", "de", "d", "et", "ou", "en",
    "au", "aux", "a", "pour", "par", "sur", "dans", "avec", "sans", "son", "sa",
    "ses", "leur", "leurs", "ce", "cet", "cette", "ces", "est", "sont", "qui",
    "que", "quoi", "qu", "ne", "pas", "plus", "moins", "tout", "tous", "se", "s",
    "il", "elle", "ils", "elles", "on", "nous", "vous", "comme", "apres", "avant",
    "nouveau", "nouvelle", "nouveaux", "nouvelles", "ce", "ca", "fait", "faire",
    # Anglais
    "the", "a", "an", "of", "to", "in", "on", "for", "with", "and", "or", "is",
    "are", "its", "it", "this", "that", "new", "says", "after", "how", "why",
    # Trop fréquents dans l'actu tech pour départager deux sujets
    "ia", "ai", "tech", "lance", "devoile", "annonce", "presente",
}

SIMILARITY_THRESHOLD = 0.6  # Au-dessus : les deux articles parlent du même sujet
MIN_SHARED_WORDS = 2        # Nombre minimum de mots importants en commun


def strip_source_suffix(title):
    """
    NewsAPI renvoie souvent les titres sous la forme "Titre - Nom du média".
    On enlève ce suffixe, sinon le nom du média fausse la comparaison.
    """
    if not title:
        return ""
    return re.split(r"\s[-–—|]\s(?=[^-–—|]*$)", title)[0]


def normalize(text):
    """
    Minuscules, accents retirés, ponctuation retirée.
    "Modèle." et "modèle" deviennent tous les deux "modele".
    """
    text = unicodedata.normalize("NFKD", text or "")
    text = "".join(c for c in text if not unicodedata.combining(c))
    text = re.sub(r"[^\w\s]", " ", text.lower())
    return re.sub(r"\s+", " ", text).strip()


def get_words(title):
    """
    Renvoie l'ensemble des mots importants du titre (sans mots vides ni suffixe média).
    "GPT-6" donne "gpt6" pour ne pas couper le nom du modèle en deux.
    """
    title = strip_source_suffix(title)
    title = re.sub(r"(\w)-(\d)", r"\1\2", title)  # GPT-6 -> GPT6, Windows-11 -> Windows11
    return {w for w in normalize(title).split() if len(w) > 1 and w not in STOPWORDS}


def get_names(title):
    """
    Renvoie les noms propres et noms de produits du titre : mots avec une majuscule
    ou un chiffre. Le premier mot est gardé aussi (souvent un nom : "SAP annonce...") ;
    les mots vides comme "Une" ou "Le" sont retirés par STOPWORDS.
    Exemple : "Faille critique dans Drupal exploitée" -> {"faille", "drupal"}
    """
    title = re.sub(r"(\w)-(\d)", r"\1\2", strip_source_suffix(title))
    tokens = re.findall(r"[\w']+", title)
    names = set()
    for token in tokens:
        has_capital = any(c.isupper() for c in token)
        if has_capital or any(c.isdigit() for c in token):
            word = normalize(token).replace(" ", "")
            if word and word not in STOPWORDS:
                names.add(word)
    return names


def similarity(title1, title2):
    """
    Mesure si deux titres parlent du même sujet.

    On utilise le coefficient de recouvrement : mots communs / taille du plus petit titre.
    Contrairement à Jaccard (mots communs / tous les mots), un titre court inclus dans un
    titre long donne un score élevé : "OpenAI lance GPT-6" et "OpenAI lance GPT-6,
    son modèle le plus puissant" sont bien le même sujet.
    """
    words1, words2 = get_words(title1), get_words(title2)
    if not words1 or not words2:
        return 0
    # "SAP annonce un ERP" et "Oracle annonce un ERP" partagent beaucoup de mots
    # mais ne parlent pas du même sujet : chaque titre cite un nom que l'autre n'a pas.
    names1, names2 = get_names(title1), get_names(title2)
    if (names1 - names2) and (names2 - names1):
        return 0
    shared = words1 & words2
    if len(shared) < MIN_SHARED_WORDS:
        return 0
    return len(shared) / min(len(words1), len(words2))


def is_duplicate(title, other_titles):
    """Vrai si le titre parle du même sujet qu'un des titres donnés."""
    return any(similarity(title, other) >= SIMILARITY_THRESHOLD for other in other_titles)


def remove_duplicates(sorted_news, already_seen_titles=()):
    """
    Supprime les doublons d'une liste d'articles TRIÉE par score décroissant.

    - Deux articles avec la même URL sont des doublons.
    - Deux articles dont les titres parlent du même sujet sont des doublons.
    - already_seen_titles : titres déjà en base (semaines précédentes), pour ne pas
      renvoyer un sujet déjà traité.

    Comme la liste est triée par score, le premier article rencontré est le meilleur :
    on le garde et on ignore les suivants qui parlent du même sujet.
    """
    unique_articles = []
    seen_urls = set()
    for article in sorted_news:
        if article.url in seen_urls:
            continue
        if is_duplicate(article.title, already_seen_titles):
            continue
        if is_duplicate(article.title, [kept.title for kept in unique_articles]):
            continue
        unique_articles.append(article)
        seen_urls.add(article.url)
    return unique_articles

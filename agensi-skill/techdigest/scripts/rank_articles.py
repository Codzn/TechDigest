#!/usr/bin/env python3
"""
TechDigest - rank_articles.py

Scores, filters, sorts and deduplicates a list of news articles.
Standard library only: no API key, no network access, no dependency.

Input: a JSON file containing either a list of articles or {"articles": [...]}.
Each article needs at least "title" and "url"; "description", "source"
and "published_at" are optional but improve scoring and output.

Usage:
    python3 rank_articles.py --input candidates.json [--top 10]
        [--threshold 4] [--keywords my_keywords.json] [--min-results 5]

Output (stdout): JSON list of the kept articles, best score first.
"""

import argparse
import json
import re
import sys

# Default profile: information systems, digital transformation, AI, industry.
# Weight = importance of the keyword. Title matches count double.
DEFAULT_KEYWORDS = {
    "artificial intelligence": 1, "intelligence artificielle": 1, "ia": 1,
    "machine learning": 1, "deep learning": 2, "neural networks": 2,
    "natural language processing": 2, "computer vision": 2,
    "openai": 2, "chatgpt": 2, "claude": 2, "llm": 2, "ai agent": 2,
    "robotics": 1, "automation": 2,
    "data science": 2, "big data": 2, "data analytics": 2,
    "cloud computing": 1, "cloud": 1, "edge computing": 2,
    "quantum computing": 2, "cybersecurity": 2, "cybersécurité": 2,
    "vulnerability": 2,
    "plm": 3, "erp": 3, "crm": 3, "pdm": 3, "cad": 2,
    "plm software": 3, "erp software": 3, "crm software": 3,
    "manufacturing execution systems": 1,
    "digital twin": 3, "jumeau numérique": 2,
    "industry 4.0": 3, "industrie 4.0": 3, "smart factory": 2,
    "industrial iot": 2, "iot in manufacturing": 2,
    "predictive maintenance": 3, "supply chain": 2,
    "sap": 2, "microsoft dynamics": 3, "oracle": 3, "salesforce": 2,
    "siemens": 2, "autodesk": 2, "dassault systemes": 2,
    "systèmes d'information": 3, "système d'information": 3,
    "transformation numérique": 1, "transformation digitale": 2,
    "digital transformation": 2,
}

TITLE_BONUS = 3          # extra points when 2+ keywords appear in the title
DUPLICATE_THRESHOLD = 0.8  # Jaccard similarity above which two titles are duplicates


def clean_text(text):
    """Lowercase, remove line breaks, dashes and punctuation, collapse spaces."""
    if not text:
        return ""
    text = re.sub(r"[\n\r\-–—]+", " ", text)
    text = re.sub(r"[^\w\s'.]", " ", text)
    return re.sub(r"\s+", " ", text).lower().strip()


def compile_keywords(keywords):
    return [
        (re.compile(r"\b" + re.escape(k.lower()) + r"\b", re.IGNORECASE), w)
        for k, w in keywords.items()
    ]


def calculate_score(title, description, patterns):
    score = 0
    title_hits = 0
    for pattern, points in patterns:
        if pattern.search(title):
            score += points * 2
            title_hits += 1
        if pattern.search(description):
            score += points
    if title_hits >= 2:
        score += TITLE_BONUS
    return score


def jaccard(title1, title2):
    w1, w2 = set(clean_text(title1).split()), set(clean_text(title2).split())
    union = w1 | w2
    return len(w1 & w2) / len(union) if union else 0


def remove_duplicates(articles):
    """Keep one article per story: the one with the highest score."""
    unique = []
    for art in articles:
        match = None
        for i, kept in enumerate(unique):
            if kept["url"] == art["url"] or jaccard(kept["title"], art["title"]) > DUPLICATE_THRESHOLD:
                match = i
                break
        if match is None:
            unique.append(art)
        elif art["score"] > unique[match]["score"]:
            unique[match] = art
    return unique


def load_articles(path):
    with open(path, encoding="utf-8") as f:
        data = json.load(f)
    if isinstance(data, dict):
        data = data.get("articles", [])
    if not isinstance(data, list):
        raise ValueError("Input must be a list of articles or {\"articles\": [...]}")
    return data


def main():
    parser = argparse.ArgumentParser(description="Rank and deduplicate news articles.")
    parser.add_argument("--input", required=True, help="JSON file with candidate articles")
    parser.add_argument("--top", type=int, default=10, help="Max articles to return")
    parser.add_argument("--threshold", type=float, default=4,
                        help="Keep articles whose score is strictly above this value")
    parser.add_argument("--keywords", help="Optional JSON file {keyword: weight} replacing the default profile")
    parser.add_argument("--min-results", type=int, default=5,
                        help="If fewer articles pass the threshold, fill up with the best remaining ones")
    args = parser.parse_args()

    keywords = DEFAULT_KEYWORDS
    if args.keywords:
        with open(args.keywords, encoding="utf-8") as f:
            keywords = {str(k): float(v) for k, v in json.load(f).items()}
    patterns = compile_keywords(keywords)

    scored = []
    for raw in load_articles(args.input):
        title = (raw.get("title") or "").strip()
        url = (raw.get("url") or "").strip()
        if not title or not url:
            continue
        description = raw.get("description") or raw.get("snippet") or ""
        art = {
            "title": title,
            "url": url,
            "description": description.strip(),
            "source": raw.get("source", ""),
            "published_at": raw.get("published_at") or raw.get("publishedAt") or "",
        }
        art["score"] = calculate_score(clean_text(title), clean_text(description), patterns)
        scored.append(art)

    scored.sort(key=lambda a: a["score"], reverse=True)
    unique = remove_duplicates(scored)

    kept = [a for a in unique if a["score"] > args.threshold]
    if len(kept) < args.min_results:
        extra = [a for a in unique if a not in kept and a["score"] > 0]
        kept += extra[: args.min_results - len(kept)]

    json.dump(kept[: args.top], sys.stdout, ensure_ascii=False, indent=2)
    print()
    print(f"# {len(scored)} candidates, {len(unique)} after dedup, {min(len(kept), args.top)} returned",
          file=sys.stderr)


if __name__ == "__main__":
    main()

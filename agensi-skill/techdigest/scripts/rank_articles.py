#!/usr/bin/env python3
"""
TechDigest - rank_articles.py

Groups candidate articles into stories and ranks the stories by how widely
they were covered. A story reported by many independent outlets is usually
more important than one covered by a single site.

Standard library only: no API key, no network access, no dependency.

Input: a JSON file containing either a list of articles or {"articles": [...]}.
Each article needs "title" and "url"; "description", "source" and
"published_at" are optional but improve grouping and output.

Usage:
    python3 rank_articles.py --input candidates.json [--top 15]
        [--keywords focus.json]

--keywords is optional: a JSON object {"keyword": weight} used only when the
user asked for a specific focus. Without it, ranking is by coverage alone.

Output (stdout): JSON list of stories, most covered first. Each story has
"title", "url", "source", "published_at", "description", "coverage"
(number of distinct sources), "score" and "other_sources".
"""

import argparse
import json
import re
import sys

STOPWORDS = {
    # English
    "a", "an", "the", "and", "or", "of", "to", "in", "on", "for", "with", "at",
    "by", "from", "as", "is", "are", "was", "were", "be", "its", "it", "this",
    "that", "after", "over", "new", "says", "say", "will", "into", "about",
    "than", "how", "why", "what", "now", "up", "out", "more", "has", "have",
    # French
    "le", "la", "les", "un", "une", "des", "du", "de", "et", "ou", "en", "au",
    "aux", "pour", "par", "sur", "dans", "avec", "son", "sa", "ses", "est",
    "sont", "qui", "que", "plus", "nouveau", "nouvelle",
    # Words too common in tech news to tell two stories apart
    "ai", "ia", "tech", "said", "told", "company", "companies", "news",
    "week", "today", "launch", "launches", "announces", "announced",
    "model", "models", "using", "used", "use", "could", "would", "its",
}

SAME_STORY_THRESHOLD = 0.4  # overlap above which two articles are the same story
MIN_SHARED = 3              # distinctive words two articles must share at least


def words(text):
    text = re.sub(r"[^\w\s]", " ", (text or "").lower())
    return {w for w in text.split() if len(w) > 1 and w not in STOPWORDS}


def similarity(a, b):
    """
    Overlap between the distinctive words of two articles (title + snippet).
    Two outlets rarely use the same headline, but they name the same
    companies, people and products: that is what this measures.
    Returns 0 unless at least MIN_SHARED words are in common.
    """
    wa = words(a["title"]) | words(a["description"])
    wb = words(b["title"]) | words(b["description"])
    if not wa or not wb:
        return 0
    shared = wa & wb
    if len(shared) < MIN_SHARED:
        return 0
    return len(shared) / min(len(wa), len(wb))


def keyword_score(article, patterns):
    title, desc = article["title"].lower(), article["description"].lower()
    score = 0
    for pattern, weight in patterns:
        if pattern.search(title):
            score += 2 * weight
        if pattern.search(desc):
            score += weight
    return score


def load_articles(path):
    with open(path, encoding="utf-8") as f:
        data = json.load(f)
    if isinstance(data, dict):
        data = data.get("articles", [])
    if not isinstance(data, list):
        raise ValueError('Input must be a list of articles or {"articles": [...]}')
    return data


def main():
    parser = argparse.ArgumentParser(description="Group and rank news stories.")
    parser.add_argument("--input", required=True, help="JSON file with candidate articles")
    parser.add_argument("--top", type=int, default=15, help="Max stories to return")
    parser.add_argument("--keywords", help="Optional JSON {keyword: weight} for a user-requested focus")
    args = parser.parse_args()

    patterns = []
    if args.keywords:
        with open(args.keywords, encoding="utf-8") as f:
            patterns = [
                (re.compile(r"\b" + re.escape(str(k).lower()) + r"\b"), float(v))
                for k, v in json.load(f).items()
            ]

    articles, seen_urls = [], set()
    for raw in load_articles(args.input):
        title = (raw.get("title") or "").strip()
        url = (raw.get("url") or "").strip()
        if not title or not url or url in seen_urls:
            continue
        seen_urls.add(url)
        articles.append({
            "title": title,
            "url": url,
            "description": (raw.get("description") or raw.get("snippet") or "").strip(),
            "source": (raw.get("source") or "").strip(),
            "published_at": raw.get("published_at") or raw.get("publishedAt") or "",
        })

    # Group articles that describe the same story.
    stories = []
    for art in articles:
        best, best_sim = None, 0
        for story in stories:
            sim = max(similarity(art, m) for m in story["members"])
            if sim > best_sim:
                best, best_sim = story, sim
        if best is not None and best_sim >= SAME_STORY_THRESHOLD:
            best["members"].append(art)
        else:
            stories.append({"lead": art, "members": [art]})

    results = []
    for story in stories:
        members = story["members"]
        sources = {m["source"] or re.sub(r"^https?://(www\.)?", "", m["url"]).split("/")[0]
                   for m in members}
        # Lead article: the one with the longest description (usually the most complete).
        lead = max(members, key=lambda m: len(m["description"]))
        coverage = len(sources)
        focus = max((keyword_score(m, patterns) for m in members), default=0) if patterns else 0
        results.append({
            "title": lead["title"],
            "url": lead["url"],
            "source": lead["source"],
            "published_at": lead["published_at"],
            "description": lead["description"],
            "coverage": coverage,
            "score": coverage + focus,
            "other_sources": [{"source": m["source"], "url": m["url"]}
                              for m in members if m is not lead],
        })

    results.sort(key=lambda r: (r["score"], r["coverage"]), reverse=True)
    json.dump(results[: args.top], sys.stdout, ensure_ascii=False, indent=2)
    print()
    print(f"# {len(articles)} articles grouped into {len(stories)} stories, "
          f"{min(len(results), args.top)} returned", file=sys.stderr)


if __name__ == "__main__":
    main()

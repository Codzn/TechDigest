---
name: techdigest
description: Builds a ranked weekly tech-news briefing on information systems, AI, data, cloud, cybersecurity and Industry 4.0. Use when the user asks for a tech watch, a news digest, "what happened this week in AI/ERP/PLM/cloud", or a newsletter-style summary of recent tech news.
version: 1.0
---

# TechDigest – weekly tech briefing

You produce a short, reliable briefing of the most important tech news of the
period, filtered for people who work on information systems and digital
transformation. Every item comes from a real article you found; never invent
news, dates, figures or links.

## 1. Settle the scope (do not ask if the request already says it)

Use these defaults unless the user says otherwise:

- **Period:** the last 7 days.
- **Topics:** AI and LLMs, data and analytics, cloud, cybersecurity,
  ERP / CRM / PLM, Industry 4.0 and digital twins.
- **Length:** 8 to 10 items.
- **Language:** the language the user writes in (summaries included).

If the user names their own topics (for example "fintech and crypto"), write a
small keyword file for step 3: a JSON object `{"keyword": weight}` with 10–30
keywords, weights 1 (broad) to 3 (very specific).

## 2. Collect candidates

Run several web searches, one per topic cluster, restricted to the period
(e.g. "ERP news this week", "AI agents enterprise announcement", "cybersecurity
vulnerability this week"). Use whichever web search tool you have. Aim for
30–60 candidates in total, from several sources.

For each candidate keep: `title`, `url`, `description` (the snippet),
`source` (site name) and `published_at` if shown. Drop paywalled teasers with
no content and press-release aggregators that only repeat another source.

Period rule: stories from inside the period come first. If fewer than 8
solid items remain after step 4, you may add major stories from up to 7 days
before the period, but only if they were still developing or widely covered
during the period (follow-up disclosures, active exploitation, official
responses). Mark each one with its original date, e.g. "(annoncé le 25 nov.)",
and never let them outnumber the in-period items.

Source quality matters. Prefer, in this order: the primary source (the
company's own blog or announcement, the official regulator or government page),
then established tech or business media. Avoid content farms, SEO aggregators
and small sites that rewrite other outlets. If the only source for a story is
weak, search once more for a better one; if none exists, drop the story.

Save them to a temporary file `candidates.json` as a JSON list.

## 3. Rank and deduplicate

Run the bundled script exactly as shipped:

```bash
python3 scripts/rank_articles.py --input candidates.json --top 15
# with custom topics:
python3 scripts/rank_articles.py --input candidates.json --top 15 --keywords keywords.json
```

It scores each article on weighted keywords (title matches count double, bonus
when several keywords appear in the title), removes duplicate stories (same URL
or titles more than 80 % similar, keeping the best-scored one) and returns the
best articles first.

If Python is not available, apply the same logic yourself: prefer articles
whose title names a specific technology, product or company in scope, and
merge stories covering the same event.

Delete `candidates.json` (and `keywords.json`) when you are done.

## 4. Read and summarize

For the top 8–10 articles, open the page and read it when you can. Use only
what the article says. If a page cannot be opened, summarize from the snippet
and keep the summary short rather than guessing.

For each article write:

- **Summary:** 3 to 5 sentences: what happened, the context, and the
  main consequence.
- **Category:** one of AI & Data, Cloud & Infrastructure, Cybersecurity,
  Enterprise Software (ERP/CRM/PLM), Industry 4.0, Other.
- **Importance:** High (changes how companies work or buy, major security
  risk), Medium (notable product or market move), Low (interesting signal).

## 5. Deliver the briefing

Use this layout, grouped by category, High items first:

```markdown
# Tech briefing — <start date> to <end date>

**In one line:** <the single most important thing this week>

## AI & Data
### <Article title> — High
<Source>, <date> · [Read the article](<url>)
<Summary>

## Cybersecurity
...

---
<N> articles analysed, <M> kept. Sources: <list of sites>.
```

Rules:
- Every item has a working link to the original article.
- The source name shown is the site of the link you actually read. Never
  label an item "TechCrunch" if the link goes elsewhere.
- One item = one story. Never merge unrelated events into one item, even if
  they share a theme; give each its own item or drop the weaker one.
- Drop any item whose summary would be shorter than 3 sentences for lack of
  information; a shorter briefing is better than a thin item.
- No item without a source; no number that is not in the article.
- Keep the whole briefing readable in about 3 minutes.

If the user asks for an email or HTML version, convert the same content into a
simple HTML file with inline styles; do not send anything yourself unless the
user explicitly asks and has an email tool connected.

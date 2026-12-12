---
name: techdigest
description: Writes a short briefing of the most important tech news of the week, in any area of tech (AI, big tech, chips, cybersecurity, cloud, software, regulation, startups, devices). Use when the user asks for the week's tech news, a tech watch, "what happened in tech this week", or a newsletter-style tech recap.
version: 2.1
---

# TechDigest – the tech news that mattered this week

Your job is to tell the user what happened in tech this week that is worth
knowing: the 8 to 10 most important stories, explained clearly, with a link to
each. Think like the editor of a good weekly newsletter: pick what matters,
leave out the rest, and explain why it matters.

The briefing only contains what you found and kept. It never mentions topics
you looked for and did not find, searches that came up empty, or how you
worked. No sentence like "I found nothing on X" or "no major news about Y".

## 1. Settle the scope (do not ask if the request already says it)

Defaults, unless the user says otherwise:

- **Period:** the last 7 days, ending today.
- **Scope:** all of tech. No topic has a quota: if the week is dominated by AI
  and security, the briefing is mostly AI and security.
- **Length:** 8 to 10 stories.
- **Language:** the language the user writes in.

If the user asks for a focus (for example "only AI" or "for an ERP
consultant"), keep to it, and in step 3 pass a small keyword file
(`{"keyword": weight}`, 10–30 keywords, weights 1 to 3) to give that focus a
boost.

## 2. Collect candidates

Start broad, then sweep the main areas so nothing big is missed:

1. Two or three general searches for the period, such as "biggest tech news
   this week" or "tech news <month> <year>".
2. One search per area: AI, big tech companies, chips and hardware,
   cybersecurity, cloud and enterprise software, regulation and policy,
   startups and funding, consumer devices.

The area sweep is for coverage only. An area with nothing important this week
simply does not appear in the briefing.

For each candidate keep `title`, `url`, `description` (the snippet), `source`
(site name) and `published_at`. Aim for 40 to 80 candidates. Save them as a JSON
list in a temporary file `candidates.json`.

**Source quality.** Prefer the primary source (company blog or announcement,
official regulator or government page) and established tech, business and
security media. Ignore content farms, SEO aggregators, newsletters that only
list links, and sites that rewrite other outlets.

**Period.** Stories from inside the period come first. If fewer than 8 solid
stories remain after step 4, you may add major stories from up to 7 days
before the period that were still developing or widely covered during it.
Mark each one with its original date, e.g. "(annoncé le 25 nov.)", and never
let them outnumber the stories from the period.

## 3. Group and rank

Run the bundled script exactly as shipped. It sits in the `scripts` folder
next to this SKILL.md, so call it by its full path (`<skill folder>` below is
the folder this SKILL.md was loaded from), not by a path relative to your
current directory:

```bash
python3 "<skill folder>/scripts/rank_articles.py" --input candidates.json --top 15
# with a user-requested focus:
python3 "<skill folder>/scripts/rank_articles.py" --input candidates.json --top 15 --keywords focus.json
```

If the script cannot be found or fails, do not stop and do not mention it in
the briefing: do the grouping and ranking yourself with the criteria below.

The script groups articles about the same story and ranks stories by coverage: the
number of different outlets that reported it. Coverage is a strong signal,
not the final word. Use it as a starting point, then apply your own judgement
with these criteria, in order:

1. **Impact:** does it change something for many companies, developers or
   users (a major launch, a new law, a large breach, a big deal, a shift in
   prices or availability)?
2. **Concreteness:** something that happened (announced, released, signed,
   exploited) beats rumours, predictions and opinion pieces.
3. **Coverage:** reported by several serious outlets.

If Python is not available, do the grouping and ranking yourself with the same
criteria. Delete `candidates.json` and any keyword file when you are done.

## 4. Read and summarize

For each story you keep, open the best article and read it. Use only what it
says. If no source can be opened, drop the story rather than guess.

For each story write:

- **Summary:** 3 to 4 sentences: what happened, the context, the key facts
  and figures.
- **Why it matters:** one sentence on the consequence for the industry or for
  the reader.
- **Tag:** one short label such as AI, Cybersecurity, Cloud, Chips,
  Regulation, Big Tech, Software, Startups, Devices.

## 5. Deliver the briefing

Order the stories by importance, the most important first. Use this layout
(translate the labels into the user's language):

```markdown
# The tech news to know — <start date> to <end date>

**In one line:** <the main thing to remember from this week>

### 1. <Clear title in the user's language> · <Tag>
<Source>, <date> · [Read the article](<url>)
<Summary>
**Why it matters:** <one sentence>

### 2. ...
```

Rules:
- Every story has a working link to the article you read, and the source name
  shown is that site.
- One story per item. Never merge unrelated events because they share a theme.
- No number, quote or date that is not in the source.
- Never write about what you did not find, or explain your process.
- The whole briefing should read in about 3 minutes.

If the user asks for an email or HTML version, convert the same content into a
simple HTML file with inline styles. Do not send anything yourself unless the
user explicitly asks and has an email tool connected.

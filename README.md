# TechDigest Intelligence

**An automated, fault-tolerant technology intelligence pipeline built with Python, NewsAPI, Gemini, SQLite, and GitHub Actions.**

TechDigest collects technology news, filters the articles relevant to information systems and digital transformation, removes duplicates, stores them in a SQLite database, generates AI-powered summaries, and sends an HTML newsletter by email.

Each article moves through explicit processing states (`PENDING` → `COMPLETED` or `FAILED`), so a crash or an API outage does not lose any work: unfinished articles are picked up again on the next run.

## Objectives

The main objective is to automate technology monitoring across topics relevant to information systems and digital transformation, including:

- Artificial intelligence and machine learning
- Cloud computing
- Cybersecurity
- Data and analytics
- Enterprise Resource Planning (ERP)
- Customer Relationship Management (CRM)
- Product Lifecycle Management (PLM)
- Industry 4.0 and digital twins
- Industrial automation and connected systems

## Architecture

```text
NewsAPI
   |
   v
News collection
   |
   v
Relevance filtering and scoring
   |
   v
Duplicate detection
   |
   v
SQLite storage  ──────────────►  every new article is stored as PENDING
   |
   v
Selection of the best PENDING / FAILED articles (ORDER BY score, LIMIT)
   |
   v
AI summarization and classification, one article at a time
   |        ├── success            → COMPLETED (summary, category, importance saved)
   |        ├── SummarizationError → FAILED, the pipeline moves on to the next article
   |        └── ExceededQuotaError → the loop stops, articles not yet processed stay PENDING
   v
HTML email generation (only successfully summarized articles)
   |
   v
Gmail SMTP delivery
```

The application is orchestrated by `main.py`. Each module has a single responsibility, and the AI module does not depend on the database: `main.py` decides what to store based on the result or the exception returned by the summarizer.

## Features

- **News collection:** Retrieves articles through NewsAPI.
- **Relevance filtering:** Uses normalized text, weighted keywords, and a configurable score threshold (`SCORE_THRESHOLD`).
- **Filter evaluation:** Measures the precision and recall of the filter on a hand-labeled dataset.
- **Duplicate detection:** Compares article titles using Jaccard similarity within a run, and URL uniqueness in the database across runs.
- **Persistent processing queue:** Stores every article in SQLite with a processing status (`PENDING`, `COMPLETED`, `FAILED`) and timestamps.
- **Prioritized processing:** Summarizes only the highest-scoring pending articles on each run.
- **AI summarization:** Uses Google's Gemini API to generate French summaries.
- **Content classification:** Enriches articles with a category and an importance level.
- **Structured AI responses:** Uses Pydantic to validate the expected response schema.
- **Retries with exponential backoff:** Retries temporary Gemini failures before giving up on an article.
- **Custom exceptions:** Distinguishes a failed article (`SummarizationError`) from an exhausted API quota (`ExceededQuotaError`).
- **HTML newsletter and email delivery:** Generates an HTML email and sends it through Gmail SMTP.
- **Automated execution and testing:** GitHub Actions runs the linter, the test suite, and the pipeline.

## Project Structure

```text
TechDigest/
├── collectors/
│   └── news_collector.py      # NewsAPI collection
├── processors/
│   ├── filtrage.py            # Text cleaning, relevance scoring, filtering
│   └── deduplicate.py         # Jaccard similarity on titles
├── database/
│   ├── db.py                  # SQLite schema and queries (processing queue)
│   └── check_db.py            # Helper to inspect the local database
├── ia/
│   ├── summarizer.py          # Gemini summarization with retries
│   └── ArticleIaGuide.py      # Pydantic schema of the AI response
├── model/
│   └── Article.py             # Article dataclass
├── mail/
│   ├── email_generator.py     # HTML newsletter generation
│   └── send_newsletter.py     # Gmail SMTP delivery
├── scripts/
│   └── evaluate_filter.py     # Precision / recall of the relevance filter
├── data/
│   └── test_articles.json     # Hand-labeled articles used for the evaluation
├── tests/                     # pytest test suite
├── exceptions.py              # Application exception hierarchy
├── main.py                    # Pipeline orchestration
├── requirements.txt
└── .github/workflows/         # GitHub Actions workflow
```

## Processing Pipeline

### 1. News collection

`collectors/news_collector.py`

Retrieves French-language news articles from the last seven days through NewsAPI.

### 2. Filtering and scoring

`processors/filtrage.py`

Normalizes the article text, skips articles without a title, a description, a URL, or a publication date, and calculates a relevance score using weighted keywords. Keywords found in the title count double.

Articles must score strictly above `SCORE_THRESHOLD` to be retained. When at least two keywords appear in the title, bonus points are added.

### 3. Duplicate detection

`processors/deduplicate.py`

Compares normalized article titles using Jaccard similarity. When two titles are too similar, the article with the highest relevance score is kept.

### 4. Storage

`database/db.py`

Every remaining article is inserted into the `articles` table with the `PENDING` status. The `url` column is `UNIQUE` and inserts use `INSERT OR IGNORE`, so an article already seen on a previous run is never stored twice.

### 5. Selection

`get_articles_to_process()` returns the `PENDING` and `FAILED` articles, ordered by descending relevance score and limited to the number of articles to process (4 by default).

### 6. AI summarization and classification

`ia/summarizer.py`

Summarizes one article per call and returns it enriched with a French summary, a category, and an importance level. The expected response is defined in `ia/ArticleIaGuide.py` and validated with Pydantic.

- Temporary errors are retried up to `MAX_RETRIES` times with exponential backoff.
- After the last attempt, a `SummarizationError` is raised.
- When the API quota is exceeded (HTTP 429 / `RESOURCE_EXHAUSTED`), an `ExceededQuotaError` is raised immediately, without retrying.

`main.py` then:

- saves the summary and marks the article `COMPLETED` on success;
- marks the article `FAILED` on `SummarizationError` and continues with the next one;
- stops the loop on `ExceededQuotaError` and keeps the articles already summarized.

If no article could be summarized, no newsletter is sent.

### 7. HTML generation and delivery

`mail/email_generator.py` builds the HTML newsletter from the summarized articles, and `mail/send_newsletter.py` sends it through Gmail SMTP.

## Database Schema

| Column | Description |
|---|---|
| `id` | Primary key |
| `title`, `description`, `url` | Article data (`url` is unique) |
| `score` | Relevance score computed by the filter |
| `published_at` | Publication date returned by NewsAPI |
| `status` | `PENDING`, `COMPLETED`, or `FAILED` (enforced by a `CHECK` constraint) |
| `summary`, `category`, `importance` | AI enrichment |
| `created_at`, `updated_at` | Timestamps |
| `embedding` | Reserved for future semantic search |

## Technologies

| Technology | Purpose |
|---|---|
| Python | Application development |
| NewsAPI and Requests | News collection |
| SQLite (`sqlite3`) | Persistent processing queue |
| Google Gemini API | Summarization and classification |
| Pydantic | Structured response validation |
| Dataclasses | Article data model |
| Regular expressions | Text normalization |
| Jaccard similarity | Duplicate detection |
| `smtplib` and `email.mime` | Email delivery |
| `python-dotenv` | Local environment configuration |
| pytest and `unittest.mock` | Automated testing without live APIs |
| GitHub Actions and Flake8 | Scheduled execution and CI |

## Installation

### Requirements

- Python 3.10 or newer
- A NewsAPI API key
- A Gemini API key
- A Gmail account with an app password

Clone the repository:

```bash
git clone https://github.com/Codzn/TechDigest.git
cd TechDigest
```

Create and activate a virtual environment.

**macOS / Linux**

```bash
python -m venv .venv
source .venv/bin/activate
```

**Windows PowerShell**

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
```

Install the dependencies:

```bash
python -m pip install --upgrade pip
pip install -r requirements.txt
```

## Configuration

### Local execution

Create a `.env` file in the project root:

```env
NEWS_API=your_newsapi_key
CLE_GEMINI=your_gemini_api_key

EMAIL_SENDER=your_address@gmail.com
PASS_EMAIL=your_gmail_app_password
RECIPIENT_EMAIL=recipient@example.com
```

`RECIPIENT_EMAIL` is optional: when it is missing, the newsletter is sent to `EMAIL_SENDER`.

Use a Gmail app password, never your regular account password.

**Never commit `.env` or any real credentials.** The `.env` file and the local database (`data/techdigest.db`) are excluded by `.gitignore`.

### GitHub Actions secrets

Configure the following repository secrets under `Settings → Secrets and variables → Actions`:

| Secret | Purpose |
|---|---|
| `NEWS_API` | NewsAPI authentication |
| `CLE_GEMINI` | Gemini API authentication |
| `EMAIL_SENDER` | Gmail sender account |
| `PASS_EMAIL` | Gmail SMTP app password |
| `RECIPIENT_EMAIL` | Newsletter recipient |

## Usage

Run the complete pipeline locally:

```bash
python main.py
```

The database is created automatically in `data/techdigest.db` on the first run.

## Testing

Run the test suite:

```bash
pytest
```

The tests never call the real external services:

- Gemini is replaced by mocks (`unittest.mock.patch`), with `side_effect` to simulate server errors and quota errors, and `call_count` to check the retry behavior.
- Database tests run on a temporary SQLite file created with pytest's `tmp_path`.
- The test suite covers filtering, deduplication, news collection errors, the database queue (insertion, duplicates, statuses, ordering and limit), the summarizer (success, retry then success, final failure, quota), and email generation and sending.

## Filter Evaluation

The relevance filter is evaluated like a classification model. `data/test_articles.json` contains articles labeled by hand with `expected_relevant`, and the script compares this label with the filter's decision:

```bash
python -m scripts.evaluate_filter
```

It prints the confusion counts (true/false positives and negatives), the misclassified articles, and two metrics:

- **Precision** = TP / (TP + FP): among the articles kept, the share that are really relevant.
- **Recall** = TP / (TP + FN): among the relevant articles, the share that the filter keeps.

Precision is the priority: the newsletter only contains a few articles, so an off-topic article costs more than a missed one.

| Version | Precision | Recall |
|---|---|---|
| Initial keyword weights | 85% | 89% |
| Generic terms (`cloud`, `AI`, `machine learning`) down-weighted, domain terms (`digital twin`, `predictive maintenance`, `industry 4.0`) up-weighted, title bonus fixed | 100% | 100% |

The dataset contains only 30 articles, and the weights were tuned on it, so these scores are optimistic: they measure how well the filter fits this dataset, not how it performs on unseen articles. A larger labeled dataset, split between tuning and testing, would give a more reliable measure.

## Automated Execution

The GitHub Actions workflow runs every Monday at 08:00 UTC and can also be started manually (`workflow_dispatch`). It:

1. installs the dependencies;
2. checks the code with Flake8;
3. runs the test suite with pytest;
4. runs the pipeline with `python main.py`.

Logs are available in the repository's **Actions** tab.

## Reliability and Error Handling

TechDigest depends on external services, so every run cannot be guaranteed to succeed. The pipeline is designed so that a failure does not lose work:

| Situation | Behavior |
|---|---|
| Temporary Gemini error (e.g. HTTP 503) | Retried with exponential backoff |
| Article still failing after `MAX_RETRIES` attempts | Marked `FAILED`, retried on a later run |
| Gemini quota exceeded (HTTP 429) | Loop stopped, remaining articles stay `PENDING` |
| Crash in the middle of a run | Articles not yet processed stay `PENDING` |
| No article summarized | No newsletter is sent |
| Article already seen on a previous run | Ignored thanks to the unique URL |

## Known Limitations

- **Ephemeral database on GitHub Actions:** each workflow run starts on a fresh machine, so the SQLite database is not kept between scheduled runs. The persistent queue currently only works for local executions.
- **No retry limit across runs:** an article that always fails stays `FAILED` and is selected again on every run.
- Keyword-based filtering may miss relevant articles that use unexpected terminology, and the evaluation dataset is small (30 articles).
- Jaccard similarity works on titles and cannot detect every semantic duplicate.
- AI-generated summaries may be incomplete or inaccurate.
- SMTP acceptance does not guarantee inbox delivery.
- Scheduled GitHub Actions runs may be delayed.

## Future Improvements

- Persist the database between GitHub Actions runs (artifact, cache, or hosted database)
- Add an attempt counter and a `BLOCKED` status for articles that fail repeatedly
- Extend the labeled dataset and keep a separate test set to evaluate the filter on unseen articles
- Semantic duplicate detection and search using embeddings
- Improved observability and reporting of partial failures
- Cloud deployment and Infrastructure as Code

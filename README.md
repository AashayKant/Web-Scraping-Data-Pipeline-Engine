# Web Scraping Data Pipeline Engine

A production-ready Python 3.12 project for scraping JavaScript-rendered websites, processing scraped records through a structured data pipeline, and storing results in PostgreSQL and MongoDB. The API is intentionally focused: trigger scraping jobs, check health, and retrieve stored records.

## Architecture Diagram

```mermaid
flowchart LR
    Client["API Client"] --> FastAPI["FastAPI REST API"]
    FastAPI --> Engine["Async Scraper Engine"]
    Engine --> Playwright["Playwright Browser Contexts"]
    Engine --> RateLimiter["Async Rate Limiter"]
    Engine --> Retry["Retry Handler"]
    Playwright --> Raw["Raw Scraped Data"]
    Raw --> Parser["Parser"]
    Parser --> Validator["Pydantic Validator"]
    Validator --> Normalizer["Normalizer"]
    Normalizer --> Postgres["PostgreSQL scraped_records"]
    Normalizer --> MongoDB["MongoDB scraped_documents"]
    FastAPI --> Postgres
```

## Features

- Playwright-based scraping for JavaScript-rendered pages.
- Reusable pagination support for next-button and URL-parameter patterns.
- Session persistence through reusable browser contexts, cookies, and headers.
- Async-compatible rate limiting.
- Exponential backoff retry handling for navigation and pagination failures.
- Async scraping, API endpoints, and database operations.
- Parser, validator, normalizer, and storage pipeline stages.
- Pydantic validation that gracefully skips invalid records.
- PostgreSQL relational storage with SQLAlchemy 2.0.
- MongoDB document storage with source URL and title indexes.
- FastAPI REST endpoints for scraping, health, and data retrieval.
- Focused pytest suite for API, validation, normalization, and retry behavior.

## Installation

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
playwright install chromium
```

On macOS or Linux, activate the virtual environment with:

```bash
source .venv/bin/activate
```

## Environment Setup

Copy the example environment file and update values as needed:

```bash
copy .env.example .env
```

Environment variables:

```env
POSTGRES_URL=postgresql+asyncpg://postgres:postgres@localhost:5432/scraping_engine
MONGODB_URL=mongodb://localhost:27017
MONGODB_DATABASE=scraping_engine
REQUESTS_PER_SECOND=2
MAX_RETRIES=3
SCRAPE_CONCURRENCY=3
PAGE_LOAD_TIMEOUT_MS=30000
DEFAULT_USER_AGENT=Mozilla/5.0 (compatible; WebScrapingDataPipelineEngine/1.0)
```

## Running PostgreSQL

Create a database named `scraping_engine` and ensure the URL in `.env` points to it. The application creates the `scraped_records` table on startup.

Example with `psql`:

```bash
createdb scraping_engine
```

## Running MongoDB

Start MongoDB locally and ensure `MONGODB_URL` points to the running instance. The application creates indexes for `source_url` and `title` on startup.

## Running Application

```bash
uvicorn app.main:app --reload
```

The API will be available at:

```text
http://127.0.0.1:8000
```

Interactive API docs:

```text
http://127.0.0.1:8000/docs
```

## API Examples

### Trigger Scrape

```bash
curl -X POST http://127.0.0.1:8000/api/scrape ^
  -H "Content-Type: application/json" ^
  -d "{\"url\":\"https://quotes.toscrape.com/js/\",\"pages\":1,\"item_selector\":\".quote\",\"title_selector\":\".author\",\"content_selector\":\".text\"}"
```

Response:

```json
{
  "job_status": "completed",
  "records_scraped": 10
}
```

### Trigger Scrape With URL Pagination

```bash
curl -X POST http://127.0.0.1:8000/api/scrape ^
  -H "Content-Type: application/json" ^
  -d "{\"url\":\"https://example.com/products\",\"pages\":5,\"page_param\":\"page\",\"item_selector\":\".product\",\"title_selector\":\".title\",\"content_selector\":\".description\"}"
```

### Trigger Scrape With Next Button Pagination

```bash
curl -X POST http://127.0.0.1:8000/api/scrape ^
  -H "Content-Type: application/json" ^
  -d "{\"url\":\"https://example.com/news\",\"pages\":3,\"next_selector\":\"a.next\",\"item_selector\":\"article\",\"title_selector\":\"h2\",\"content_selector\":\"p\"}"
```

### Pipeline Status

```bash
curl http://127.0.0.1:8000/api/status
```

Response:

```json
{
  "status": "healthy"
}
```

### Get Records

```bash
curl http://127.0.0.1:8000/api/data
```

## Folder Structure

```text
web-scraping-data-pipeline-engine/
├── app/
│   ├── api/
│   │   ├── routes/
│   │   │   ├── scrape.py
│   │   │   └── data.py
│   │   └── dependencies.py
│   ├── core/
│   │   ├── config.py
│   │   ├── rate_limiter.py
│   │   └── retry_handler.py
│   ├── database/
│   │   ├── postgres.py
│   │   ├── mongodb.py
│   │   └── models.py
│   ├── pipeline/
│   │   ├── parser.py
│   │   ├── validator.py
│   │   └── normalizer.py
│   ├── scraper/
│   │   ├── browser.py
│   │   ├── paginator.py
│   │   ├── session_manager.py
│   │   └── scraper_engine.py
│   ├── schemas/
│   │   ├── scrape_request.py
│   │   └── scrape_response.py
│   └── main.py
├── tests/
├── requirements.txt
├── .env.example
├── README.md
└── .gitignore
```

## Testing

```bash
pytest
```

## GitHub Setup

```bash
git init
git add .
git commit -m "Initial commit"
git branch -M main
git remote add origin https://github.com/AashayKant/Web-Scraping-Data-Pipeline-Engine.git
git push -u origin main
```

## Future Improvements

- Add scrape-job persistence for long-running jobs.
- Add domain-specific parser profiles.
- Add optional duplicate detection against existing database records.
- Add richer scrape result filtering and pagination on `/api/data`.

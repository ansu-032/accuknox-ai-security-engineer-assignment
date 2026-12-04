# Task 1.1 – Books API Retrieval & Storage

Fetches book records from the Open Library Search API, stores them in a local SQLite database (`books.db`) using **SQLAlchemy 2.0 ORM**, and prints the stored records.

## How It Works

1. Sends a `GET` request to `https://openlibrary.org/search.json?q=human&limit=5` via `requests`.
2. Extracts only `title`, `author_name` (joined if multiple), and `first_publish_year` from each result.
3. Creates the `books` table in `books.db` using SQLAlchemy ORM (`Book` model) and inserts only new records to avoid duplicates across runs.
4. If the API cannot be reached, logs a warning and falls back to displaying any records already saved in `books.db`.
5. Queries all stored records ordered by `id` and prints them to the terminal.

## Files

- `main.py` — API fetch, SQLAlchemy ORM storage, and terminal display logic.
- `books.db` — Local SQLite database storing the retrieved books.

## How to Run

Install dependencies from `../requirements.txt` (`requests`, `sqlalchemy`), then run:

```bash
python3 main.py
```

# Task 1.3 – CSV Data Import to SQLite

Reads user records from a CSV file (`users.csv`), stores them in a local SQLite database (`users.db`) using **SQLAlchemy 2.0 ORM**, and prints the stored records.

## How It Works

1. Reads `name` and `email` rows from `users.csv` using Python's `csv.DictReader`.
2. Creates the `users` table in `users.db` using SQLAlchemy ORM (`User` model with a unique `email` constraint).
3. Checks for existing emails before inserting so repeated runs skip duplicates without errors.
4. Queries all stored users ordered by `id` and prints them to the terminal.

## Files

- `users.csv` — Input CSV dataset containing sample `name` and `email` records.
- `main.py` — CSV reader, SQLAlchemy ORM import, and terminal display logic.
- `users.db` — Local SQLite database storing the imported users.

## How to Run

Install dependencies from `../requirements.txt` (`sqlalchemy`), then run:

```bash
python3 main.py
```

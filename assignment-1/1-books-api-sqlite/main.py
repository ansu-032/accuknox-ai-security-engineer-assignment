"""Fetch book data from the Open Library API, store it via SQLAlchemy ORM, and display it."""

from pathlib import Path
import requests
from sqlalchemy import Integer, String, create_engine, inspect, select
from sqlalchemy.orm import DeclarativeBase, Mapped, Session, mapped_column

API_URL = "https://openlibrary.org/search.json?q=human&limit=5"
DB_PATH = Path(__file__).resolve().parent / "books.db"
ENGINE = create_engine(f"sqlite:///{DB_PATH}")


class Base(DeclarativeBase):
    pass


class Book(Base):
    __tablename__ = "books"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    title: Mapped[str] = mapped_column(String, nullable=False)
    author: Mapped[str] = mapped_column(String, nullable=False)
    publication_year: Mapped[int | None] = mapped_column(Integer, nullable=True)


def fetch_books(api_url: str) -> list[tuple[str, str, int | None]]:
    """Fetch book records from the Open Library search API."""
    response = requests.get(api_url, timeout=15)
    response.raise_for_status()
    docs = response.json().get("docs", [])

    books = []
    for doc in docs:
        title = doc.get("title") or "Unknown"
        authors = doc.get("author_name") or []
        author = ", ".join(authors) if authors else "Unknown"
        publication_year = doc.get("first_publish_year")
        books.append((title, author, publication_year))
    return books


def store_books(books: list[tuple[str, str, int | None]]) -> None:
    """Create the books table if needed and store fetched books via SQLAlchemy ORM."""
    Base.metadata.create_all(ENGINE)

    with Session(ENGINE) as session:
        for title, author, publication_year in books:
            existing = session.scalar(
                select(Book).where(
                    Book.title == title,
                    Book.author == author,
                    Book.publication_year == publication_year,
                )
            )
            if not existing:
                session.add(
                    Book(
                        title=title,
                        author=author,
                        publication_year=publication_year,
                    )
                )
        session.commit()


def display_books() -> None:
    """Read and print all stored books from the SQLite database using SQLAlchemy ORM."""
    if not DB_PATH.exists() or not inspect(ENGINE).has_table(Book.__tablename__):
        print("No books stored yet.")
        return

    with Session(ENGINE) as session:
        books = session.scalars(select(Book).order_by(Book.id)).all()

    print(f"Stored Books ({len(books)} records):")
    print("-" * 60)
    for book in books:
        year_display = book.publication_year if book.publication_year is not None else "N/A"
        print(f"{book.id}. {book.title}")
        print(f"   Author: {book.author} | Year: {year_display}\n")
    print("-" * 60)


def main() -> None:
    try:
        books = fetch_books(API_URL)
        store_books(books)
    except requests.RequestException as exc:
        print(f"Warning: Could not reach the API ({exc}).")
        print("Showing existing records from local database instead:\n")

    display_books()


if __name__ == "__main__":
    main()

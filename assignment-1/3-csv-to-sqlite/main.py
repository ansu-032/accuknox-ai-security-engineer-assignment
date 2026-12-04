"""Read user records from a CSV file and store them in SQLite via SQLAlchemy ORM."""

import csv
from pathlib import Path
from sqlalchemy import Integer, String, create_engine, inspect, select
from sqlalchemy.orm import DeclarativeBase, Mapped, Session, mapped_column

BASE_DIR = Path(__file__).resolve().parent
CSV_PATH = BASE_DIR / "users.csv"
DB_PATH = BASE_DIR / "users.db"
ENGINE = create_engine(f"sqlite:///{DB_PATH}")


class Base(DeclarativeBase):
    pass


class User(Base):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    name: Mapped[str] = mapped_column(String, nullable=False)
    email: Mapped[str] = mapped_column(String, nullable=False, unique=True)


def read_users_csv(csv_path: Path) -> list[tuple[str, str]]:
    """Read (name, email) pairs from a CSV file."""
    with csv_path.open(mode="r", encoding="utf-8", newline="") as file:
        reader = csv.DictReader(file)
        users: list[tuple[str, str]] = []
        for row in reader:
            name = (row.get("name") or "").strip()
            email = (row.get("email") or "").strip()
            if name and email:
                users.append((name, email))
        return users


def import_users(users: list[tuple[str, str]]) -> int:
    """Create the users table if needed and insert non-duplicate users via SQLAlchemy ORM."""
    Base.metadata.create_all(ENGINE)
    inserted = 0

    with Session(ENGINE) as session:
        for name, email in users:
            existing = session.scalar(select(User).where(User.email == email))
            if not existing:
                session.add(User(name=name, email=email))
                inserted += 1
        session.commit()

    return inserted


def display_users() -> None:
    """Read and print all stored users from the SQLite database using SQLAlchemy ORM."""
    if not DB_PATH.exists() or not inspect(ENGINE).has_table(User.__tablename__):
        print("No users stored yet.")
        return

    with Session(ENGINE) as session:
        users = session.scalars(select(User).order_by(User.id)).all()

    print(f"Stored Users ({len(users)} records):")
    print("-" * 50)
    for user in users:
        print(f"{user.id}. {user.name} <{user.email}>")
    print("-" * 50)


def main() -> None:
    users = read_users_csv(CSV_PATH)
    inserted = import_users(users)
    print(f"Imported {inserted} new user(s) from {CSV_PATH.name}.\n")
    display_users()


if __name__ == "__main__":
    main()

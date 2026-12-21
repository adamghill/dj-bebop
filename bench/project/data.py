"""Deterministic data: the same rows in every mode, so pages can be compared byte for byte."""

import datetime as dt
from decimal import Decimal


def create():
    from django.contrib.auth import get_user_model
    from django.core.management import call_command

    from project.shop.models import Author, Book, Publisher, Review

    call_command("migrate", verbosity=0, run_syncdb=True)
    user = get_user_model().objects.create_superuser("admin", "admin@example.com", "pw")
    for i in range(50):
        get_user_model().objects.create_user(f"user{i}", f"user{i}@example.com", "pw")

    publishers = Publisher.objects.bulk_create(
        Publisher(name=f"Publisher {i}", country=["US", "GB", "FR", "DE"][i % 4]) for i in range(8)
    )
    authors = Author.objects.bulk_create(
        Author(
            name=f"Author {i}",
            email=f"author{i}@example.com",
            born=dt.date(1950 + i % 50, 1 + i % 12, 1 + i % 28),
        )
        for i in range(120)
    )
    base = dt.datetime(2024, 1, 1, 9, 30, tzinfo=dt.UTC)
    books = Book.objects.bulk_create(
        Book(
            title=f"Book number {i}",
            isbn=f"978{i:010d}",
            author=authors[i % len(authors)],
            publisher=publishers[i % len(publishers)],
            pages=100 + (i * 37) % 900,
            price=Decimal(f"{5 + i % 95}.{i % 100:02d}"),
            rating=round(1 + (i % 40) / 10, 1),
            in_print=i % 3 != 0,
            published=dt.date(2000 + i % 25, 1 + i % 12, 1 + i % 28),
            updated=base + dt.timedelta(hours=i * 7, minutes=i),
            website=f"https://example.com/books/{i}" if i % 2 else "",
        )
        for i in range(500)
    )
    Review.objects.bulk_create(
        Review(
            book=books[i % 20],
            reviewer=f"Reviewer {i}",
            stars=1 + i % 5,
            created=base + dt.timedelta(days=i),
            verified=i % 2 == 0,
        )
        for i in range(200)
    )
    # Fixed salt and timestamps: the user pages must not differ between processes.
    from django.contrib.auth.hashers import make_password

    get_user_model().objects.update(
        password=make_password("pw", salt="benchsalt"), date_joined=base, last_login=None
    )
    user.refresh_from_db()
    return user


def freeze_last_login():
    """Run after Client.force_login(), which stamps last_login with now()."""
    from django.contrib.auth import get_user_model

    get_user_model().objects.update(last_login=dt.datetime(2024, 6, 1, 12, tzinfo=dt.UTC))

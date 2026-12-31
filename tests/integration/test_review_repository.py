"""Integration tests for ReviewRepository against a real SQLite database.

These tests use the `session` fixture from tests/conftest.py. Each read calls
session.expire_all() first, so the value comes from the database and not
from SQLAlchemy's in-memory copy.
"""

from models.review import Review
from repositories.review import ReviewRepository
from schemas.review import ReviewFilters


def make_review(movie_title="Dune", language="English", ratings=5):
    """Build an unsaved Review with a valid comment and creator id 1."""
    return Review(
        movie_title=movie_title,
        language="English",
        ratings=ratings,
        comments="Great movie, loved it",
        created_by=1,
    )


def test_add_saves_review_so_get_can_find_it(session):
    """A review saved with add can be read back with get."""
    repo = ReviewRepository(session)
    review = make_review()

    repo.add(review)
    session.expire_all()  # forget the cached object so get() reads the database
    found = repo.get(review.review_id)

    assert found is not None
    assert found.movie_title == "Dune"


def test_get_returns_none_for_missing_review(session):
    """get returns None when no review has that id."""
    repo = ReviewRepository(session)

    assert repo.get(999) is None


def test_get_all_returns_every_saved_review(session):
    """get_all returns every review that was saved."""
    repo = ReviewRepository(session)
    repo.add(make_review("Dune"))
    repo.add(make_review("Heat"))
    session.expire_all()

    titles = [review.movie_title for review in repo.get_all(ReviewFilters())]

    assert sorted(titles) == ["Dune", "Heat"]


def test_save_updates_the_stored_row(session):
    """A change made and saved through save is stored in the database."""
    repo = ReviewRepository(session)
    review = repo.add(make_review(ratings=3))

    review.ratings = 5
    repo.save(review)
    session.expire_all()
    found = repo.get(review.review_id)

    assert found.ratings == 5


def test_delete_removes_the_stored_row(session):
    """A review removed with delete can no longer be read."""
    repo = ReviewRepository(session)
    review = repo.add(make_review())
    review_id = review.review_id

    repo.delete(review)
    session.expire_all()

    assert repo.get(review_id) is None

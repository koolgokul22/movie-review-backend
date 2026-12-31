"""Unit tests for ReviewService. The repository is replaced with a MagicMock.

Because the repository is a mock, these tests check only the service's own
logic: which repository methods it calls, with what arguments, and what it
returns. They do not touch a database.
"""

from unittest.mock import MagicMock

import pytest

from models.review import Review
from schemas.review import ReviewCreate, ReviewFilters, ReviewPatch, ReviewUpdate
from services.exceptions import ReviewNotFound
from services.reviews import ReviewService


def test_missing_review_raises_not_found():
    """get_review_by_review_id raises ReviewNotFound when the repository returns None."""
    # arrange
    repo = MagicMock()
    repo.get.return_value = None
    service = ReviewService(repo)

    # act
    with pytest.raises(ReviewNotFound):
        service.get_review_by_review_id(2)


def test_not_found_error_names_the_review_id():
    """The ReviewNotFound error carries the id that was looked up."""
    repo = MagicMock()
    repo.get.return_value = None
    service = ReviewService(repo)

    with pytest.raises(ReviewNotFound) as excinfo:
        service.get_review_by_review_id(2)

    assert excinfo.value.review_id == 2


def test_existing_review_is_returned():
    """get_review_by_review_id returns the review the repository found."""
    repo = MagicMock()
    data = {
        "review_id": 1,
        "movie_title": "Dune",
        "language": "English",
        "ratings": 5,
        "comments": "Great movie overall",
        "created_by": 1,
    }
    review = Review(**data)
    repo.get.return_value = review
    service = ReviewService(repo)

    result = service.get_review_by_review_id(1)

    assert result is review


def test_create_review_saves_with_creator():
    """post_review adds the review through the repository with the creator set."""
    repo = MagicMock()
    service = ReviewService(repo)
    data = ReviewCreate(
        movie_title="Dune",
        language="English",
        ratings=5,
        comments="Great movie overall",
    )

    result = service.post_review(data)

    assert repo.add.call_count == 1
    saved = repo.add.call_args.args[0]
    assert saved.movie_title == "Dune"
    assert saved.created_by == 1
    assert result is repo.add.return_value


def test_update_review_replaces_fields_and_sets_updater():
    """update_review replaces every field and records who made the change."""
    existing = Review(
        review_id=1,
        movie_title="Dune",
        language="English",
        ratings=5,
        comments="Great movie overall",
        created_by=1,
    )
    repo = MagicMock()
    repo.get.return_value = existing
    service = ReviewService(repo)
    data = ReviewUpdate(
        movie_title="Dune 2",
        language="English",
        ratings=4,
        comments="Even better sequel",
    )

    result = service.update_review(1, data)

    assert existing.movie_title == "Dune 2"
    assert existing.ratings == 4
    assert existing.comments == "Even better sequel"
    assert existing.updated_by == 1
    repo.save.assert_called_once_with(existing)
    assert result is repo.save.return_value


def test_patch_review_changes_only_sent_fields():
    """patch_review changes the sent fields and leaves the others alone."""
    existing = Review(
        review_id=1,
        movie_title="Dune",
        language="English",
        ratings=5,
        comments="Great movie overall",
        created_by=1,
    )
    repo = MagicMock()
    repo.get.return_value = existing
    repo.save.return_value = existing
    service = ReviewService(repo)
    data = ReviewPatch(ratings=2)

    result = service.patch_review(1, data)

    assert result.ratings == 2
    assert result.movie_title == "Dune"
    assert result.comments == "Great movie overall"
    assert result.updated_by == 1
    repo.save.assert_called_once_with(existing)


def test_delete_review_removes_the_fetched_review():
    """delete_review looks up the review and passes it to the repository's delete."""
    existing = Review(
        review_id=1,
        movie_title="Dune",
        language="English",
        ratings=5,
        comments="Great movie overall",
        created_by=1,
    )
    repo = MagicMock()
    repo.get.return_value = existing
    service = ReviewService(repo)

    service.delete_review(1)

    repo.get.assert_called_once_with(1)
    repo.delete.assert_called_once_with(existing)
    repo.save.assert_not_called()


def test_list_reviews_returns_all_from_repo():
    """get_all_reviews returns the list the repository gives back."""
    reviews = [
        Review(
            review_id=1,
            movie_title="Dune",
            language="English",
            ratings=5,
            comments="Great movie overall",
            created_by=1,
        )
    ]
    repo = MagicMock()
    repo.get_all.return_value = reviews
    service = ReviewService(repo)

    filters = ReviewFilters()

    result = service.get_all_reviews(filters)

    repo.get_all.assert_called_once_with(filters)
    assert result is reviews


def test_update_missing_review_raises_and_saves_nothing():
    """update_review on a missing id raises ReviewNotFound and does not save."""
    repo = MagicMock()
    repo.get.return_value = None
    service = ReviewService(repo)
    data = ReviewUpdate(
        movie_title="Dune 2",
        language="English",
        ratings=4,
        comments="Even better sequel",
    )

    with pytest.raises(ReviewNotFound):
        service.update_review(2, data)

    repo.save.assert_not_called()


def test_patch_missing_review_raises_and_saves_nothing():
    """patch_review on a missing id raises ReviewNotFound and does not save."""
    repo = MagicMock()
    repo.get.return_value = None
    service = ReviewService(repo)
    data = ReviewPatch(ratings=2)

    with pytest.raises(ReviewNotFound):
        service.patch_review(2, data)

    repo.save.assert_not_called()


def test_delete_missing_review_raises_and_deletes_nothing():
    """delete_review on a missing id raises ReviewNotFound and does not delete."""
    repo = MagicMock()
    repo.get.return_value = None
    service = ReviewService(repo)

    with pytest.raises(ReviewNotFound):
        service.delete_review(2)

    repo.delete.assert_not_called()


def test_empty_patch_does_not_save():
    """A PATCH with no fields does not save, so audit fields stay unchanged."""
    existing = Review(
        review_id=1,
        movie_title="Dune",
        language="English",
        ratings=5,
        comments="Great movie overall",
        created_by=1,
    )
    repo = MagicMock()
    repo.get.return_value = existing
    repo.save.return_value = existing
    service = ReviewService(repo)
    data = ReviewPatch()

    service.patch_review(1, data)

    repo.save.assert_not_called()

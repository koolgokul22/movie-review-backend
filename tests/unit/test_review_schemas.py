"""Unit tests for the review schemas: the validation rules for each request shape.

These tests build the schemas directly, with no HTTP request or database.
"""

import pytest
from pydantic import ValidationError

from models.review import Review
from schemas.review import ReviewCreate, ReviewPatch, ReviewRead, ReviewUpdate


def test_create_accepts_valid_review():
    """A valid body builds a ReviewCreate with the values as given."""
    # arrange and act: building the schema runs the validation rules
    review = ReviewCreate(
        movie_title="Dune",
        language="English",
        ratings=5,
        comments="Great movie overall",
    )

    # assert: the values are stored as given
    assert review.movie_title == "Dune"
    assert review.ratings == 5
    assert review.comments == "Great movie overall"


@pytest.mark.parametrize("ratings", [0, 6])
def test_create_rejects_rating_outside_1_to_5(ratings):
    """Ratings of 0 and 6 are outside the 1 to 5 range and are rejected."""
    with pytest.raises(ValidationError):
        ReviewCreate(
            movie_title="Dune",
            language="English",
            ratings=ratings,
            comments="Great movie overall",
        )


def test_create_rejects_empty_title():
    """An empty movie title is rejected."""
    with pytest.raises(ValidationError):
        ReviewCreate(
            movie_title="",
            language="English",
            ratings=5,
            comments="Great movie overall",
        )


def test_create_rejects_short_comment():
    """A comment shorter than 5 characters is rejected."""
    with pytest.raises(ValidationError):
        ReviewCreate(movie_title="Dune", language="English", ratings=5, comments="Ok")


@pytest.mark.parametrize("ratings", [1, 5])
def test_create_accepts_rating_at_each_limit(ratings):
    """The lowest and highest ratings, 1 and 5, are accepted."""
    review = ReviewCreate(
        movie_title="Dune",
        language="English",
        ratings=ratings,
        comments="Great movie overall",
    )

    assert review.ratings == ratings


def test_create_accepts_title_of_255_characters():
    """A title of exactly 255 characters, the maximum, is accepted."""
    review = ReviewCreate(
        movie_title="T" * 255,
        language="English",
        ratings=5,
        comments="Great movie overall",
    )

    assert len(review.movie_title) == 255


def test_create_rejects_title_of_256_characters():
    """A title of 256 characters is one over the maximum and is rejected."""
    with pytest.raises(ValidationError):
        ReviewCreate(
            movie_title="T" * 256,
            language="English",
            ratings=5,
            comments="Great movie overall",
        )


def test_create_accepts_comment_of_5_characters():
    """A comment of exactly 5 characters, the minimum, is accepted."""
    review = ReviewCreate(
        movie_title="Dune", language="English", ratings=5, comments="Great"
    )

    assert len(review.comments) == 5


def test_create_rejects_comment_of_4_characters():
    """A comment of 4 characters is one under the minimum and is rejected."""
    with pytest.raises(ValidationError):
        ReviewCreate(movie_title="Dune", language="English", ratings=5, comments="Good")


def test_create_accepts_comment_of_500_characters():
    """A comment of exactly 500 characters, the maximum, is accepted."""
    review = ReviewCreate(
        movie_title="Dune", language="English", ratings=5, comments="C" * 500
    )

    assert len(review.comments) == 500


def test_create_rejects_comment_of_501_characters():
    """A comment of 501 characters is one over the maximum and is rejected."""
    with pytest.raises(ValidationError):
        ReviewCreate(
            movie_title="Dune", language="English", ratings=5, comments="C" * 501
        )


def test_patch_accepts_empty_body():
    """An empty PATCH body is valid and sends no fields."""
    patch = ReviewPatch()

    assert patch.model_dump(exclude_unset=True) == {}


def test_patch_rejects_rating_above_5():
    """A PATCH rating of 9 is above the maximum and is rejected."""
    with pytest.raises(ValidationError):
        ReviewPatch(ratings=9)


def test_patch_rejects_explicit_null():
    """A PATCH that sends null for a field is rejected."""
    with pytest.raises(ValidationError):
        ReviewPatch(comments=None)


@pytest.mark.parametrize(
    "field, value",
    [
        ("movie_title", ""),
        ("movie_title", "T" * 256),
        ("ratings", 0),
        ("ratings", 6),
        ("comments", "Good"),
        ("comments", "C" * 501),
    ],
)
def test_patch_rejects_values_outside_limits(field, value):
    """Each PATCH field rejects a value just outside its allowed range."""
    with pytest.raises(ValidationError):
        ReviewPatch(**{field: value})


@pytest.mark.parametrize(
    "field, value",
    [
        ("movie_title", "T"),
        ("movie_title", "T" * 255),
        ("ratings", 1),
        ("ratings", 5),
        ("comments", "Great"),
        ("comments", "C" * 500),
    ],
)
def test_patch_accepts_values_at_limits(field, value):
    """Each PATCH field accepts the smallest and largest allowed values."""
    patch = ReviewPatch(**{field: value})

    assert getattr(patch, field) == value


def test_update_requires_every_field():
    """A PUT body without every field is rejected."""
    with pytest.raises(ValidationError):
        ReviewUpdate(movie_title="Dune 2", language="English", ratings=4)


def test_read_builds_from_a_review_object():
    """ReviewRead can be built directly from a Review object."""
    review = Review(
        review_id=1,
        movie_title="Dune",
        language="English",
        ratings=5,
        comments="Great movie overall",
        created_by=1,
    )

    read = ReviewRead.model_validate(review)

    assert read.review_id == 1
    assert read.movie_title == "Dune"
    assert read.created_by == 1

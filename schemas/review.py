"""Request and response shapes for reviews.

Schemas check incoming data (length and range rules) and control what the
API returns. They are separate from the database model in models/review.py.
"""

from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field, field_validator


class ReviewFields(BaseModel):
    """The fields a client sends, with their validation rules."""

    movie_title: str = Field(min_length=1, max_length=255)
    ratings: int = Field(ge=1, le=5)
    comments: str = Field(min_length=5, max_length=500)


class ReviewCreate(ReviewFields):
    """Body for POST: every field is required."""


class ReviewUpdate(ReviewFields):
    """Body for PUT: every field is required, and the whole review is replaced."""


class ReviewPatch(ReviewFields):
    """Body for PATCH: every field is optional, and only the sent fields change."""

    movie_title: str | None = Field(default=None, min_length=1, max_length=255)
    ratings: int | None = Field(default=None, ge=1, le=5)
    comments: str | None = Field(default=None, min_length=5, max_length=500)

    @field_validator("movie_title", "ratings", "comments")
    @classmethod
    def reject_explicit_null(cls, value):
        """Reject null for a field that was sent.

        A field that is left out keeps its default and is not validated, so
        only an explicit null reaches this check.

        Raises:
            ValueError: if the value is None.
        """
        # Fields that are left out are not validated, so only an explicit null reaches here
        if value is None:
            raise ValueError("must not be null")
        return value


class ReviewRead(ReviewFields):
    """Response shape for a review, including its id and audit fields.

    from_attributes lets this schema be built from a Review object instead of a dict.
    """

    model_config = ConfigDict(from_attributes=True)

    review_id: int
    created_at: datetime
    updated_at: datetime
    created_by: int
    updated_by: int | None

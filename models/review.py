"""Database model for reviews."""

from sqlmodel import Field

from models.audit_base import AuditBase


class ReviewBase(AuditBase):
    """Review columns shared by the table model: title, rating, and comments."""

    movie_title: str = Field(index=True, min_length=1, max_length=255)
    ratings: int = Field(ge=1, le=5)
    comments: str = Field(min_length=5, max_length=500)


class Review(ReviewBase, table=True):
    """A row in the review table. review_id is the primary key."""

    review_id: int | None = Field(default=None, primary_key=True)

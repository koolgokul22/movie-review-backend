"""Database model for reviews."""

from enum import StrEnum

from sqlalchemy import String
from sqlmodel import Field

from models.audit_base import AuditBase


class Language(StrEnum):
    """Language of the reviewed movie."""

    ENGLISH = "English"
    TAMIL = "Tamil"
    HINDI = "Hindi"
    TELUGU = "Telugu"
    MALAYALAM = "Malayalam"
    KANNADA = "Kannada"
    BENGALI = "Bengali"
    MARATHI = "Marathi"
    PUNJABI = "Punjabi"
    SPANISH = "Spanish"
    FRENCH = "French"
    GERMAN = "German"
    ITALIAN = "Italian"
    PORTUGUESE = "Portuguese"
    RUSSIAN = "Russian"
    MANDARIN = "Mandarin"
    JAPANESE = "Japanese"
    KOREAN = "Korean"


class ReviewBase(AuditBase):
    """Review columns shared by the table model: title, language, rating, comments."""

    movie_title: str = Field(index=True, min_length=1, max_length=255)
    language: Language = Field(sa_type=String(length=20), index=True)
    ratings: int = Field(ge=1, le=5)
    comments: str = Field(min_length=5, max_length=500)


class Review(ReviewBase, table=True):
    """A row in the review table. review_id is the primary key."""

    review_id: int | None = Field(default=None, primary_key=True)

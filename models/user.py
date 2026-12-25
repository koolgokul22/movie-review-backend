"""Database model for users, who are the creators and editors of reviews."""

from enum import StrEnum

from sqlalchemy import String
from sqlmodel import Field, SQLModel


class UserRole(StrEnum):
    """Permission level of a user."""

    ADMIN = "admin"
    USER = "user"


class User(SQLModel, table=True):
    """A row in the user table. user_id is the primary key."""

    user_id: int | None = Field(default=None, primary_key=True)
    username: str = Field(unique=True, max_length=50)
    fullname: str
    email: str = Field(unique=True, max_length=254)
    role: UserRole = Field(sa_type=String(length=20))

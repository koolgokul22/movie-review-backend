"""Audit columns (who created or changed a row, and when) shared by table models."""

from datetime import UTC, datetime

from sqlmodel import Field, SQLModel


def get_time_utc():
    """Return the current time in UTC."""
    return datetime.now(UTC)


class AuditBase(SQLModel):
    """Fields that record who created or last changed a row, and when.

    created_at and created_by are set once. updated_at changes on every
    update, and updated_by is set when someone edits the row.
    """

    created_at: datetime = Field(default_factory=get_time_utc)
    updated_at: datetime = Field(
        default_factory=get_time_utc, sa_column_kwargs={"onupdate": get_time_utc}
    )
    created_by: int = Field(foreign_key="user.user_id")
    updated_by: int | None = Field(default=None, foreign_key="user.user_id")

"""Data the app creates when it starts."""

import logging

from sqlalchemy import Engine
from sqlmodel import Session, select

from models.review import Review
from models.user import User, UserRole
from repositories.review import ReviewRepository
from schemas.review import ReviewCreate
from scripts.seed_reviews import build_reviews
from services.reviews import ReviewService

logger = logging.getLogger(__name__)


def ensure_default_user(session: Session) -> None:
    """Create a user if there are none, so that reviews have a creator.

    The first user gets id 1, which is ReviewService.USER_ID.
    """
    if session.exec(select(User)).first() is not None:
        return
    session.add(
        User(
            username="system",
            fullname="System",
            email="system@example.com",
            role=UserRole.USER,
        )
    )
    session.commit()
    logger.info("Created the default user")


def load_demo_reviews(session: Session) -> None:
    """Add the sample reviews if the review table is empty."""
    if session.exec(select(Review)).first() is not None:
        return
    service = ReviewService(ReviewRepository(session))
    reviews = build_reviews()
    for review in reviews:
        service.post_review(ReviewCreate(**review))
    logger.info("Added %d demo reviews", len(reviews))


def prepare_data(engine: Engine, *, seed_demo_data: bool) -> None:
    """Create the default user and, if asked, the demo reviews."""
    with Session(engine) as session:
        ensure_default_user(session)
        if seed_demo_data:
            load_demo_reviews(session)

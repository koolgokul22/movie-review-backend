"""FastAPI dependencies that build the database session, repository, and service.

Routes ask for ReviewServiceDep, and FastAPI builds the chain:
session -> repository -> service.
"""

from typing import Annotated

from fastapi import Depends
from sqlmodel import Session

from core.database import get_session
from repositories.review import ReviewRepository
from services.reviews import ReviewService

SessionDep = Annotated[Session, Depends(get_session)]


def get_review_repo(session: SessionDep) -> ReviewRepository:
    """Build a repository on top of the request's database session."""
    return ReviewRepository(session)


ReviewRepoDep = Annotated[ReviewRepository, Depends(get_review_repo)]


def get_review_service(repo: ReviewRepoDep) -> ReviewService:
    """Build a service on top of the request's repository."""
    return ReviewService(repo)


ReviewServiceDep = Annotated[ReviewService, Depends(get_review_service)]

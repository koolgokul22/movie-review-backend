"""HTTP endpoints for movie reviews.

Each route reads the request, calls the review service, and returns the
result. Errors such as a missing review are raised as exceptions and turned
into responses by the handlers in core/exception_handlers.py.
"""

from typing import Annotated

from fastapi import APIRouter, Query, status

from routes.deps import ReviewServiceDep
from schemas.review import (
    ReviewCreate,
    ReviewFilters,
    ReviewPatch,
    ReviewRead,
    ReviewUpdate,
)

router = APIRouter(prefix="/reviews", tags=["reviews"])


@router.get("/", response_model=list[ReviewRead])
def get_all_reviews(
    filters: Annotated[ReviewFilters, Query()], service: ReviewServiceDep
):
    """List reviews, 20 per page by default, with optional filters."""
    return service.get_all_reviews(filters)


@router.get("/{review_id}", response_model=ReviewRead)
def get_review_by_review_id(review_id: int, service: ReviewServiceDep):
    """Return one review by id. Responds 404 if it does not exist."""
    return service.get_review_by_review_id(review_id)


@router.post("/", response_model=ReviewRead, status_code=status.HTTP_201_CREATED)
def post_review(review: ReviewCreate, service: ReviewServiceDep):
    """Create a review. Responds 201 with the saved review."""
    return service.post_review(review)


@router.put(
    "/{review_id}",
    response_model=ReviewRead,
)
def update_review(review_id: int, review: ReviewUpdate, service: ReviewServiceDep):
    """Replace every field of a review. Responds 404 if it does not exist."""
    return service.update_review(review_id, review)


@router.patch("/{review_id}", response_model=ReviewRead)
def patch_review(review_id: int, review: ReviewPatch, service: ReviewServiceDep):
    """Change only the sent fields of a review. Responds 404 if it does not exist."""
    return service.patch_review(review_id, review)


@router.delete("/{review_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_review(review_id: int, service: ReviewServiceDep):
    """Delete a review. Responds 204 with no body, or 404 if it does not exist."""
    service.delete_review(review_id)

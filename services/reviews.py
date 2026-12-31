"""Business rules for movie reviews.

The service sits between the routes and the repository. It decides what
happens to a review (for example, raising ReviewNotFound for a missing id)
and calls the repository to read or write the data.
"""

from models.review import Review
from repositories.review import ReviewRepository
from schemas.review import (
    ReviewCreate,
    ReviewFilters,
    ReviewPatch,
    ReviewUpdate,
)
from services.exceptions import ReviewNotFound


class ReviewService:
    """Create, read, update, and delete reviews."""

    # Placeholder for the signed-in user until authentication exists.
    USER_ID = 1

    def __init__(self, repo: ReviewRepository):
        """Store the repository that this service reads and writes through."""
        self.repo = repo

    def get_review_by_review_id(self, review_id: int) -> Review:
        """Return the review with this id.

        Raises:
            ReviewNotFound: if no review has this id.
        """
        review = self.repo.get(review_id)
        if review is None:
            raise ReviewNotFound(review_id)
        return review

    def get_all_reviews(self, filters: ReviewFilters) -> list[Review]:
        """Return one page of reviews that match the filters."""
        return self.repo.get_all(filters)

    def post_review(self, review: ReviewCreate) -> Review:
        """Save a new review, recording the current user as its creator."""
        reviewModel = Review(**review.model_dump(), created_by=self.USER_ID)
        return self.repo.add(reviewModel)

    def update_review(self, review_id: int, review: ReviewUpdate) -> Review:
        """Replace every field of an existing review (PUT).

        Raises:
            ReviewNotFound: if no review has this id.
        """
        reviewModel = self.get_review_by_review_id(review_id)
        reviewModel.sqlmodel_update(review.model_dump())
        reviewModel.updated_by = self.USER_ID
        return self.repo.save(reviewModel)

    def patch_review(self, review_id: int, review: ReviewPatch) -> Review:
        """Change only the fields the client sent (PATCH).

        If the request sends no fields, the review is returned unchanged and
        nothing is saved, so the audit fields are not touched.

        Raises:
            ReviewNotFound: if no review has this id.
        """
        reviewModel = self.get_review_by_review_id(review_id)
        changes = review.model_dump(exclude_unset=True)
        if not changes:
            return reviewModel
        reviewModel.sqlmodel_update(changes)
        reviewModel.updated_by = self.USER_ID
        return self.repo.save(reviewModel)

    def delete_review(self, review_id: int) -> None:
        """Delete the review with this id.

        Raises:
            ReviewNotFound: if no review has this id.
        """
        reviewModel = self.get_review_by_review_id(review_id)
        return self.repo.delete(reviewModel)

"""Exceptions raised by the service layer."""


class ReviewNotFound(Exception):
    """Raised when a review id does not match any stored review."""

    def __init__(self, review_id: int):
        """Remember the missing id and build the error message from it."""
        self.review_id = review_id
        super().__init__(f"Review {review_id} is not found")

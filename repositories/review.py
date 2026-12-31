"""Database access for reviews.

The repository is the only place that runs queries against the review
table. Methods that write to the database commit the session before returning.
"""

from sqlmodel import Session, select

from models.review import Review
from schemas.review import ReviewFilters


class ReviewRepository:
    """Read and write Review rows through a SQLModel session."""

    def __init__(self, session: Session):
        """Store the session that all queries in this repository use."""
        self.session = session

    def get(self, review_id: int) -> Review | None:
        """Return the review with this primary key, or None if it does not exist."""
        return self.session.get(Review, review_id)

    def get_all(self, filters: ReviewFilters) -> list[Review]:
        """Return one page of the reviews that match the filters, oldest first."""
        statement = select(Review)
        if filters.language is not None:
            statement = statement.where(Review.language == filters.language)
        if filters.min_rating is not None:
            statement = statement.where(Review.ratings >= filters.min_rating)
        if filters.search is not None:
            # autoescape treats % and _ in the search text as ordinary characters
            statement = statement.where(
                Review.movie_title.icontains(filters.search, autoescape=True)
            )
        statement = (
            statement.order_by(Review.review_id)
            .offset(filters.offset)
            .limit(filters.limit)
        )
        return self.session.exec(statement).all()

    def add(self, review: Review) -> Review:
        """Insert a new review, commit it, and return it with its generated id."""
        self.session.add(review)
        self.session.commit()
        self.session.refresh(review)
        return review

    def delete(self, review: Review) -> None:
        """Remove a review from the table and commit."""
        self.session.delete(review)
        self.session.commit()

    def save(self, review: Review) -> Review:
        """Write changes to an existing review, commit, and return the refreshed row."""
        self.session.add(review)
        self.session.commit()
        self.session.refresh(review)
        return review

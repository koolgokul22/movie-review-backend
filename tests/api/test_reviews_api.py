"""API tests: send real HTTP requests to the app and check status codes and bodies.

Each test gets its own temporary database through the `client` fixture in
tests/api/conftest.py.
"""

import pytest
from fastapi.testclient import TestClient

from core.config import get_config
from core.database import get_session
from main import app
from models.review import Language

VALID_REVIEW = {
    "movie_title": "Dune",
    "language": "English",
    "ratings": 5,
    "comments": "Great movie overall",
}


def create_review(client, **changes):
    """Create a review through the API and return its JSON body.

    Pass keyword arguments to override fields of VALID_REVIEW.
    """
    body = {**VALID_REVIEW, **changes}
    response = client.post("/api/v1/reviews/", json=body)
    assert response.status_code == 201
    return response.json()


def test_health_check_reports_healthy(client):
    """GET /api/v1/health returns a healthy status message."""
    response = client.get("/api/v1/health")

    assert response.status_code == 200
    assert "Healthy" in response.json()["status"]


def test_root_redirects_to_docs(client):
    """GET / redirects to the /docs page."""
    response = client.get("/", follow_redirects=False)

    assert response.status_code in (302, 307)
    assert response.headers["location"] == "/docs"


def test_list_reviews_is_empty_at_start(client):
    """A new database has no reviews, so the list is empty."""
    response = client.get("/api/v1/reviews/")

    assert response.status_code == 200
    assert response.json() == []


def test_list_reviews_returns_every_created_review(client):
    """The list includes every review that was created."""
    create_review(client, movie_title="Dune")
    create_review(client, movie_title="Heat")

    response = client.get("/api/v1/reviews/")

    assert response.status_code == 200
    titles = sorted(review["movie_title"] for review in response.json())
    assert titles == ["Dune", "Heat"]


def test_create_review_returns_201_with_the_saved_review(client):
    """POST with a valid body returns 201 and the saved review with an id."""
    response = client.post("/api/v1/reviews/", json=VALID_REVIEW)

    assert response.status_code == 201
    data = response.json()
    assert data["movie_title"] == "Dune"
    assert data["review_id"] is not None


def test_create_review_with_bad_rating_returns_422(client):
    """POST with a rating above 5 returns 422 and names the rating field."""
    response = client.post("/api/v1/reviews/", json={**VALID_REVIEW, "ratings": 9})

    assert response.status_code == 422
    error = response.json()["error"]
    assert error["code"] == "VALIDATION_ERRORS"
    assert error["message"] == "Invalid Request"
    assert error["details"][0]["field"] == "ratings"


def test_get_review_returns_the_created_review(client):
    """GET by id returns the review that was created with that id."""
    created = create_review(client)

    response = client.get(f"/api/v1/reviews/{created['review_id']}")

    assert response.status_code == 200
    assert response.json()["movie_title"] == "Dune"


def test_get_missing_review_returns_404_with_error_envelope(client):
    """GET for an id that does not exist returns 404 in the error format."""
    response = client.get("/api/v1/reviews/999")

    assert response.status_code == 404
    error = response.json()["error"]
    assert error["code"] == "REVIEW_NOT_FOUND"
    assert error["details"] == []


def test_put_replaces_every_field(client):
    """PUT with a full body replaces all three fields of the review."""
    created = create_review(client)
    new_body = {
        "movie_title": "Dune 2",
        "language": "English",
        "ratings": 4,
        "comments": "Even better sequel",
    }

    response = client.put(f"/api/v1/reviews/{created['review_id']}", json=new_body)

    assert response.status_code == 200
    data = response.json()
    assert data["movie_title"] == "Dune 2"
    assert data["ratings"] == 4
    assert data["comments"] == "Even better sequel"


def test_put_missing_review_returns_404(client):
    """PUT for an id that does not exist returns 404."""
    response = client.put("/api/v1/reviews/999", json=VALID_REVIEW)

    assert response.status_code == 404
    assert response.json()["error"]["code"] == "REVIEW_NOT_FOUND"


def test_put_with_missing_field_returns_422(client):
    """PUT without every required field returns 422."""
    created = create_review(client)

    response = client.put(
        f"/api/v1/reviews/{created['review_id']}",
        json={"movie_title": "Dune 2", "language": "English", "ratings": 4},
    )

    assert response.status_code == 422
    assert response.json()["error"]["code"] == "VALIDATION_ERRORS"


def test_patch_changes_only_sent_fields(client):
    """PATCH with one field changes that field and leaves the others as they were."""
    created = create_review(client)

    response = client.patch(
        f"/api/v1/reviews/{created['review_id']}", json={"ratings": 2}
    )

    assert response.status_code == 200
    data = response.json()
    assert data["ratings"] == 2
    assert data["movie_title"] == "Dune"
    assert data["comments"] == "Great movie overall"


def test_patch_with_explicit_null_returns_422(client):
    """PATCH that sends null for a field returns 422 and names that field."""
    created = create_review(client)

    response = client.patch(
        f"/api/v1/reviews/{created['review_id']}", json={"comments": None}
    )

    assert response.status_code == 422
    error = response.json()["error"]
    assert error["code"] == "VALIDATION_ERRORS"
    assert error["details"][0]["field"] == "comments"


def test_patch_missing_review_returns_404(client):
    """PATCH for an id that does not exist returns 404."""
    response = client.patch("/api/v1/reviews/999", json={"ratings": 2})

    assert response.status_code == 404
    assert response.json()["error"]["code"] == "REVIEW_NOT_FOUND"


def test_delete_removes_the_review(client):
    """DELETE returns 204, and a later GET for that id returns 404."""
    created = create_review(client)
    review_url = f"/api/v1/reviews/{created['review_id']}"

    response = client.delete(review_url)

    assert response.status_code == 204
    assert client.get(review_url).status_code == 404


def test_delete_missing_review_returns_404(client):
    """DELETE for an id that does not exist returns 404."""
    response = client.delete("/api/v1/reviews/999")

    assert response.status_code == 404
    assert response.json()["error"]["code"] == "REVIEW_NOT_FOUND"


def test_unexpected_error_returns_500_and_logs_it(client, caplog):
    """An unexpected error returns a 500 in the error format and is logged."""

    def broken_session():
        """Stand in for get_session and fail as if the database were down."""
        raise RuntimeError("database is down")
        yield  # never reached; makes this a generator like get_session

    app.dependency_overrides[get_session] = broken_session
    # raise_server_exceptions=False lets the 500 response come back instead of re-raising
    failing_client = TestClient(app, raise_server_exceptions=False)

    response = failing_client.get("/api/v1/reviews/")

    assert response.status_code == 500
    error = response.json()["error"]
    assert error["code"] == "INTERNAL_SERVER_ERROR"
    # The client gets a generic message; the real reason goes to the server log only
    assert error["message"] == "Something went wrong"
    assert "database is down" not in response.text
    assert error["details"] == []
    assert "Unhandled error on GET /api/v1/reviews/" in caplog.text
    assert "database is down" in caplog.text


def test_api_title_comes_from_service_name(client):
    response = client.get("/openapi.json")

    assert response.json()["info"]["title"] == get_config().SERVICE_NAME


def test_list_is_paged_with_20_by_default(client):
    for number in range(25):
        create_review(client, movie_title=f"Movie {number}")

    first = client.get("/api/v1/reviews/").json()
    second = client.get("/api/v1/reviews/?offset=20").json()

    assert len(first) == 20
    assert [review["movie_title"] for review in second] == [
        f"Movie {number}" for number in range(20, 25)
    ]


@pytest.mark.parametrize(
    "query, expected",
    [
        ("limit=1", ["Dune"]),
        ("language=Tamil", ["Vikram"]),
        ("min_rating=4", ["Dune", "Vikram"]),
        ("search=DUN", ["Dune"]),
        ("language=Tamil&min_rating=5", []),
        ("search=%25", []),
    ],
)
def test_list_filters(client, query, expected):
    create_review(client, movie_title="Dune", ratings=5)
    create_review(client, movie_title="Vikram", language="Tamil", ratings=4)
    create_review(client, movie_title="Heat", ratings=2)

    response = client.get(f"/api/v1/reviews/?{query}")

    assert response.status_code == 200
    assert [review["movie_title"] for review in response.json()] == expected


@pytest.mark.parametrize(
    "query, field",
    [
        ("limit=0", "limit"),
        ("limit=101", "limit"),
        ("offset=-1", "offset"),
        ("min_rating=6", "min_rating"),
        ("language=Klingon", "language"),
    ],
)
def test_list_rejects_bad_query(client, query, field):
    response = client.get(f"/api/v1/reviews/?{query}")

    assert response.status_code == 422
    assert response.json()["error"]["details"][0]["field"] == field


@pytest.mark.parametrize("language", [None, "Klingon"])
def test_create_requires_a_supported_language(client, language):
    body = {**VALID_REVIEW, "language": language}

    response = client.post("/api/v1/reviews/", json=body)

    assert response.status_code == 422
    assert response.json()["error"]["details"][0]["field"] == "language"


@pytest.mark.parametrize("language", list(Language))
def test_every_supported_language_is_accepted(client, language):
    review = create_review(client, language=language.value)

    assert review["language"] == language.value

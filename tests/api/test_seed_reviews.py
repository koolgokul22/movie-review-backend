"""Tests for the review seed script, run against the app with a temporary database."""

from collections import Counter

from scripts.seed_reviews import build_reviews, seed_reviews


def test_seed_adds_50_reviews_once(client):
    def send(method, path, body):
        response = client.request(method, path, json=body)
        assert response.is_success
        return response.json()

    assert seed_reviews(send) == 50
    assert seed_reviews(send) == 0
    assert len(client.get("/api/v1/reviews/?limit=100").json()) == 50


def test_seed_data_covers_four_languages():
    counts = Counter(review["language"] for review in build_reviews())

    assert counts == {"English": 13, "Tamil": 13, "Hindi": 12, "Telugu": 12}

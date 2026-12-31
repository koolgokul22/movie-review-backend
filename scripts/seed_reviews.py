"""Add 50 sample movie reviews through the API.

Run from the project root, with the address of a running server:
    python -m scripts.seed_reviews http://127.0.0.1:8000

Nothing is added if the server already has reviews. The ratings and
comments are made-up sample data.
"""

import json
import logging
import sys
from collections.abc import Callable
from urllib.request import Request, urlopen

from core.logging_config import configure_logging

logger = logging.getLogger(__name__)

REVIEWS_PATH = "/api/v1/reviews/"

# (movie_title, ratings, comments), grouped by language
SEED_REVIEWS = {
    "English": [
        ("Inception", 5, "A clever dream heist that rewards close attention."),
        ("The Dark Knight", 5, "Heath Ledger's Joker is unforgettable."),
        ("Interstellar", 5, "Big science ideas and a moving father-daughter story."),
        ("The Shawshank Redemption", 5, "Patient, warm and deeply satisfying."),
        ("Forrest Gump", 4, "Charming and emotional, if a little sentimental."),
        ("The Godfather", 5, "Superb performances and writing."),
        ("Titanic", 4, "A sweeping romance with a spectacular final hour."),
        ("The Matrix", 5, "Fresh action and a bold concept that still holds up."),
        ("Avengers: Endgame", 4, "A rewarding payoff for long-time fans."),
        ("Joker", 4, "Unsettling and brilliantly acted."),
        ("Oppenheimer", 4, "Dense and gripping, with striking sound design."),
        ("Dune: Part Two", 5, "Stunning visuals and a stronger pace."),
        ("Jurassic World", 3, "Fun dinosaur spectacle with thin characters."),
    ],
    "Tamil": [
        ("Nayakan", 5, "Kamal Haasan is extraordinary in this crime drama."),
        ("Anbe Sivam", 5, "Funny, humane and thoughtful."),
        ("Thalapathi", 5, "A powerful friendship, backed by great music."),
        ("Baasha", 4, "A full mass entertainer with an iconic flashback."),
        ("Enthiran", 3, "Ambitious sci-fi, but the climax goes on too long."),
        ("Vikram Vedha", 5, "A smart cat and mouse thriller."),
        ("96", 4, "A gentle, nostalgic love story."),
        ("Asuran", 5, "Raw and intense, with a terrific Dhanush."),
        ("Soorarai Pottru", 5, "Inspiring and energetic."),
        ("Jai Bhim", 5, "A hard-hitting courtroom drama that stays with you."),
        ("Vikram", 4, "Stylish action and a great ensemble."),
        ("Ponniyin Selvan: I", 4, "Grand and beautifully shot."),
        ("Jailer", 3, "Rajinikanth carries an uneven second half."),
    ],
    "Hindi": [
        ("Sholay", 5, "A timeless adventure with memorable characters."),
        ("Dilwale Dulhania Le Jayenge", 4, "A warm romance with popular songs."),
        ("Lagaan", 5, "A long film that earns every minute."),
        ("3 Idiots", 5, "Very funny, with a clear message about learning."),
        ("Dangal", 5, "Strong performances and wrestling that feels real."),
        ("Zindagi Na Milegi Dobara", 4, "A breezy road trip about friendship."),
        ("Swades", 4, "Quiet and sincere."),
        ("Andhadhun", 5, "Twist after twist, and darkly funny."),
        ("Gully Boy", 4, "Energetic music and a grounded underdog story."),
        ("Queen", 4, "A delightful journey of self-discovery."),
        ("Pathaan", 3, "Glossy action fun if you skip the logic."),
        ("12th Fail", 5, "Simple, honest and motivating."),
    ],
    "Telugu": [
        ("Baahubali: The Beginning", 5, "Huge spectacle, ending on a great hook."),
        ("Baahubali 2: The Conclusion", 5, "Grand action and strong emotion."),
        ("RRR", 5, "Over-the-top in the best way."),
        ("Eega", 4, "A wildly original revenge story told through a fly."),
        ("Magadheera", 4, "An entertaining reincarnation tale."),
        ("Pokiri", 4, "Sharp dialogue and a memorable twist."),
        ("Arjun Reddy", 3, "A committed lead, but a hero who is hard to like."),
        ("Mahanati", 5, "A graceful biopic of Savitri."),
        ("Jersey", 5, "An emotional cricket drama."),
        ("Ala Vaikunthapurramuloo", 4, "A light family entertainer with catchy songs."),
        ("Pushpa: The Rise", 4, "Allu Arjun owns the screen."),
        ("Sita Ramam", 4, "A classic-style romance with beautiful music."),
    ],
}


def build_reviews() -> list[dict]:
    """Return the sample reviews as POST bodies."""
    return [
        {
            "movie_title": title,
            "language": language,
            "ratings": ratings,
            "comments": comments,
        }
        for language, movies in SEED_REVIEWS.items()
        for title, ratings, comments in movies
    ]


def seed_reviews(send: Callable[[str, str, dict | None], object]) -> int:
    """Post the sample reviews and return how many were added.

    send(method, path, body) performs one request and returns the JSON reply.
    """
    if send("GET", f"{REVIEWS_PATH}?limit=1", None):
        logger.info("Reviews already exist, skipping seed.")
        return 0

    reviews = build_reviews()
    for review in reviews:
        send("POST", REVIEWS_PATH, review)
    logger.info("Added %d reviews.", len(reviews))
    return len(reviews)


def main(base_url: str) -> None:
    """Seed the server at base_url."""
    if not base_url.startswith(("http://", "https://")):
        raise SystemExit("The address must start with http:// or https://")

    def send(method: str, path: str, body: dict | None) -> object:
        """Send one JSON request. An HTTP error status raises HTTPError."""
        request = Request(
            base_url.rstrip("/") + path,
            data=None if body is None else json.dumps(body).encode(),
            headers={"Content-Type": "application/json"},
            method=method,
        )
        # A sleeping free server can take about a minute to answer
        with urlopen(request, timeout=120) as response:
            return json.load(response)

    seed_reviews(send)


if __name__ == "__main__":
    configure_logging()
    if len(sys.argv) != 2:
        raise SystemExit("Usage: python -m scripts.seed_reviews <server address>")
    main(sys.argv[1])

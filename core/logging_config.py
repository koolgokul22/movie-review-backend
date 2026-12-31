"""Logging setup shared by the app and the scripts.

Log messages must not include secrets (such as DB_URL), request bodies,
or personal data.
"""

import logging


def configure_logging() -> None:
    """Send INFO and higher messages to the console. Safe to call more than once."""
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s %(levelname)s %(name)s: %(message)s",
    )

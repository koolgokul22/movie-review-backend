"""Tests for foreign key checks and the data created at startup."""

import pytest
from sqlalchemy.exc import IntegrityError
from sqlmodel import select

from core.startup import ensure_default_user, prepare_data
from models.review import Language, Review
from models.user import User
from scripts.seed_users import SEED_USERS, add_missing_users


def test_review_for_a_missing_user_is_rejected(session):
    session.add(
        Review(
            movie_title="Dune",
            language=Language.ENGLISH,
            ratings=5,
            comments="Great movie overall",
            created_by=999,
        )
    )

    with pytest.raises(IntegrityError):
        session.commit()


def test_default_user_has_id_1_and_is_created_once(session):
    ensure_default_user(session)

    users = session.exec(select(User)).all()

    assert [(user.user_id, user.username) for user in users] == [(1, "system")]


@pytest.mark.parametrize("seed_demo_data, expected", [(False, 0), (True, 50)])
def test_demo_reviews_load_only_when_asked(session, seed_demo_data, expected):
    engine = session.get_bind()

    prepare_data(engine, seed_demo_data=seed_demo_data)
    prepare_data(engine, seed_demo_data=seed_demo_data)

    assert len(session.exec(select(Review)).all()) == expected


def test_sample_users_are_added_alongside_the_default_user(session):
    assert add_missing_users(session) == len(SEED_USERS)
    assert add_missing_users(session) == 0

"""Seed the user table with 25 sample users from Tamil Nadu cities.

Run from the project root:
    python -m scripts.seed_users

Running it again does nothing if users already exist.
"""

import logging

from sqlmodel import Session, select

from core.database import create_tables, engine
from core.logging_config import configure_logging
from models.user import User, UserRole

logger = logging.getLogger(__name__)

# (fullname, username, city). The User model has no city column,
# so the city is kept here as a reference for the sample data.
SEED_USERS = [
    ("Arun Kumar", "arun.kumar", "Chennai"),
    ("Priya Lakshmi", "priya.lakshmi", "Coimbatore"),
    ("Karthik Raja", "karthik.raja", "Madurai"),
    ("Divya Bharathi", "divya.bharathi", "Tiruchirappalli"),
    ("Suresh Babu", "suresh.babu", "Salem"),
    ("Meena Kumari", "meena.kumari", "Tirunelveli"),
    ("Vignesh Selvan", "vignesh.selvan", "Erode"),
    ("Kavitha Murugan", "kavitha.murugan", "Vellore"),
    ("Senthil Nathan", "senthil.nathan", "Thanjavur"),
    ("Anitha Devi", "anitha.devi", "Tiruppur"),
    ("Ramesh Pandian", "ramesh.pandian", "Dindigul"),
    ("Lakshmi Narayanan", "lakshmi.narayanan", "Kanchipuram"),
    ("Ganesh Moorthy", "ganesh.moorthy", "Cuddalore"),
    ("Revathi Shankar", "revathi.shankar", "Thoothukudi"),
    ("Ashok Velu", "ashok.velu", "Nagercoil"),
    ("Sangeetha Mani", "sangeetha.mani", "Karur"),
    ("Murugan Subramani", "murugan.subramani", "Namakkal"),
    ("Nithya Arumugam", "nithya.arumugam", "Pudukkottai"),
    ("Dinesh Kannan", "dinesh.kannan", "Tiruvannamalai"),
    ("Gayathri Iyer", "gayathri.iyer", "Hosur"),
    ("Prakash Raj", "prakash.raj", "Krishnagiri"),
    ("Saranya Ravi", "saranya.ravi", "Dharmapuri"),
    ("Mohan Dass", "mohan.dass", "Ramanathapuram"),
    ("Hema Latha", "hema.latha", "Sivakasi"),
    ("Jayaraman Pillai", "jayaraman.pillai", "Kumbakonam"),
]


def seed_users() -> None:
    create_tables()

    with Session(engine) as session:
        if session.exec(select(User)).first() is not None:
            logger.info("Users already exist, skipping seed.")
            return

        for index, (fullname, username, _city) in enumerate(SEED_USERS):
            role = UserRole.ADMIN if index == 0 else UserRole.USER
            session.add(
                User(
                    username=username,
                    fullname=fullname,
                    email=f"{username}@example.com",
                    role=role,
                )
            )
        session.commit()

    logger.info("Added %d users.", len(SEED_USERS))


if __name__ == "__main__":
    configure_logging()
    seed_users()

"""Application entry point: creates the FastAPI app, its routes, and its startup steps."""

import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI

from core.config import get_config
from core.database import create_tables, engine
from core.exception_handlers import register_exception_handlers
from core.logging_config import configure_logging
from core.startup import prepare_data
from models.review import Review  # noqa: F401 (registers the review table)
from models.user import User  # noqa: F401 (registers the user table)
from routes import health, reviews, root

configure_logging()
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Create database tables on startup. Runs once when the app starts and stops."""
    logger.info("Application starting")
    create_tables()
    prepare_data(engine, seed_demo_data=get_config().SEED_DEMO_DATA)
    yield
    logger.info("Application stopped")


API_V1 = "/api/v1"

app = FastAPI(
    title=get_config().SERVICE_NAME,
    summary="REST API for managing movie reviews",
    description="CRUD API for creating, retrieving, updating, and deleting movie reviews.",
    version="1.0.0",
    contact={"name": "Gokulkumar R", "email": "popcorn.critic@example.com"},
    terms_of_service="https://example.com/terms",
    license_info={"name": "WTFPL", "url": "http://www.wtfpl.net/"},
    servers=[
        {"url": "/", "description": "Current host"},
        {
            "url": "http://127.0.0.1:8000",
            "description": "Local development (default port)",
        },
        {
            "url": "http://localhost:8080",
            "description": "Local development (alternate port)",
        },
    ],
    openapi_tags=[
        {
            "name": "reviews",
            "description": "Create, retrieve, update, and delete movie reviews.",
        },
        {"name": "health", "description": "Service status and health checks."},
    ],
    lifespan=lifespan,
)

app.include_router(root.router)
app.include_router(health.router, prefix=API_V1)
app.include_router(reviews.router, prefix=API_V1)
register_exception_handlers(app)

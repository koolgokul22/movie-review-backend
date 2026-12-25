"""Root endpoint that sends visitors to the API documentation."""

from fastapi import APIRouter
from fastapi.responses import RedirectResponse

router = APIRouter()


@router.get("/", include_in_schema=False)
def root():
    """Redirect the root URL to /docs."""
    return RedirectResponse(url="/docs")

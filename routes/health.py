"""Health-check endpoint for monitoring that the service is running."""

from fastapi import APIRouter

router = APIRouter()


@router.get("/health", tags=["health"])
def health():
    """Report that the service is up."""
    return {"status": "Healthy 💪🚀... flexing on 100% uptime, no worries 😁"}

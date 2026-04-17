"""Health check endpoint."""

from fastapi import APIRouter

router = APIRouter(tags=["health"])


@router.get("/health")
def health() -> dict:
    """Basic health check for load balancers and sanity checks."""
    return {"status": "ok"}

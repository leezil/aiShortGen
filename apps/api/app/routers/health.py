from fastapi import APIRouter

from app.config import settings

RENDER_PIPELINE_VERSION = "burn-subtitle-v3"

router = APIRouter(tags=["health"])


@router.get("/health")
def health():
    return {
        "status": "ok",
        "gemini_configured": bool(settings.gemini_api_key),
        "pexels_configured": bool(settings.pexels_api_key),
        "render_pipeline_version": RENDER_PIPELINE_VERSION,
    }

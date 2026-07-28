"""
FastAPI Router for YouTube Metadata & Info Fetching.
"""
from fastapi import APIRouter, HTTPException, Query
from shorts_engine.services.youtube_service import YouTubeService

router = APIRouter(prefix="/api/youtube", tags=["YouTube"])


@router.get("/info")
async def get_youtube_info(url: str = Query(..., description="YouTube video URL")):
    if not YouTubeService.validate_url(url):
        raise HTTPException(status_code=400, detail="Invalid YouTube URL format")

    try:
        info = YouTubeService.get_video_info(url)
        return info
    except ValueError as ve:
        raise HTTPException(status_code=400, detail=str(ve)) from ve
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to fetch YouTube metadata: {e}") from e

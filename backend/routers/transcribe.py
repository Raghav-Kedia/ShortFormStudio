"""
FastAPI Router for Standalone Transcription & Translation.
"""
from typing import Optional
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field

from shorts_engine.config import settings
from shorts_engine.services.caption_service import CaptionService

from shorts_engine.services.youtube_service import YouTubeService

router = APIRouter(prefix="/api/transcribe", tags=["Transcribe"])


class TranscribeRequest(BaseModel):
    filename: Optional[str] = Field(default=None, description="Uploaded media filename in uploads directory")
    youtube_url: Optional[str] = Field(default=None, description="Direct YouTube video/audio URL")
    language: Optional[str] = Field(default="auto", description="Spoken language code e.g. 'en', 'es', 'hi', or 'auto'")
    task: str = Field(default="transcribe", description="'transcribe' or 'translate' to English")


@router.post("")
async def transcribe_media(req: TranscribeRequest):
    if not req.filename and not req.youtube_url:
        raise HTTPException(status_code=400, detail="Either 'filename' or 'youtube_url' must be provided")

    file_path = None
    is_temp_yt_file = False

    if req.youtube_url:
        try:
            yt_service = YouTubeService()
            file_path = yt_service.download_audio(req.youtube_url, output_dir=settings.uploads_dir)
            is_temp_yt_file = True
        except ValueError as ve:
            raise HTTPException(status_code=400, detail=str(ve)) from ve
        except Exception as e:
            raise HTTPException(status_code=500, detail=f"Failed to download YouTube audio: {e}") from e
    elif req.filename:
        file_path = settings.uploads_dir / req.filename
        if not file_path.exists():
            raise HTTPException(status_code=404, detail=f"Uploaded file '{req.filename}' not found")

    caption_service = CaptionService()
    try:
        res = caption_service.transcribe_full_text(
            audio_or_video_path=file_path,
            language=req.language,
            task=req.task,
        )
        return res
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Transcription failed: {e}") from e
    finally:
        # Auto-delete temp YouTube download audio file or uploaded file
        if file_path and file_path.exists():
            try:
                file_path.unlink()
            except Exception:
                pass

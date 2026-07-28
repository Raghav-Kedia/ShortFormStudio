"""
FastAPI Router for Standalone Transcription & Translation.
"""
from typing import Optional
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field

from shorts_engine.config import settings
from shorts_engine.services.caption_service import CaptionService

router = APIRouter(prefix="/api/transcribe", tags=["Transcribe"])


class TranscribeRequest(BaseModel):
    filename: str = Field(..., description="Uploaded media filename in uploads directory")
    language: Optional[str] = Field(default="auto", description="Spoken language code e.g. 'en', 'es', 'hi', or 'auto'")
    task: str = Field(default="transcribe", description="'transcribe' or 'translate' to English")


@router.post("")
async def transcribe_media(req: TranscribeRequest):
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
        if file_path.exists():
            try:
                file_path.unlink()
            except Exception:
                pass

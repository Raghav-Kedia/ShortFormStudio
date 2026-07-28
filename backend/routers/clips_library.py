"""
FastAPI Router for B-Roll Clip Library & Voice Embeddings Management.
"""
from pathlib import Path
from typing import List
import shutil
import uuid

from fastapi import APIRouter, HTTPException, UploadFile, File
from shorts_engine.config import settings
from shorts_engine.services.assembly_service import AssemblyService
from backend.models.api_models import BrollSegmentResponse

router = APIRouter(prefix="/api/library", tags=["Library"])

KOKORO_VOICES = [
    "af_heart", "af_bella", "af_nicole", "af_aoede", "af_kore", "af_sarah", "af_sky",
    "am_adam", "am_michael", "am_george", "am_eric", "am_liam", "am_onyx", "am_puck",
    "bf_emma", "bf_isabella", "bm_george", "bm_lewis"
]


@router.get("/segments", response_model=List[BrollSegmentResponse])
async def list_segments():
    segments_dir = settings.default_segments_dir
    if not segments_dir.exists():
        segments_dir.mkdir(parents=True, exist_ok=True)
        return []

    valid_exts = {".mp4", ".mov", ".mkv", ".webm", ".avi"}
    segments: List[BrollSegmentResponse] = []

    for f in sorted(segments_dir.glob("*")):
        if f.is_file() and f.suffix.lower() in valid_exts:
            info = AssemblyService.get_video_info(f)
            segments.append(
                BrollSegmentResponse(
                    filename=f.name,
                    path=str(f),
                    size_bytes=f.stat().st_size,
                    width=info.get("width"),
                    height=info.get("height"),
                )
            )

    return segments


@router.post("/upload-segment", response_model=BrollSegmentResponse)
async def upload_segment(file: UploadFile = File(...)):
    segments_dir = settings.default_segments_dir
    segments_dir.mkdir(parents=True, exist_ok=True)

    safe_name = f"broll_{uuid.uuid4().hex[:6]}_{file.filename}"
    dest_path = segments_dir / safe_name

    with open(dest_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)

    info = AssemblyService.get_video_info(dest_path)
    return BrollSegmentResponse(
        filename=dest_path.name,
        path=str(dest_path),
        size_bytes=dest_path.stat().st_size,
        width=info.get("width"),
        height=info.get("height"),
    )


@router.post("/upload-segments", response_model=List[BrollSegmentResponse])
async def upload_segments(files: List[UploadFile] = File(...)):
    segments_dir = settings.default_segments_dir
    segments_dir.mkdir(parents=True, exist_ok=True)

    uploaded: List[BrollSegmentResponse] = []
    for file in files:
        safe_name = f"broll_{uuid.uuid4().hex[:6]}_{file.filename}"
        dest_path = segments_dir / safe_name

        with open(dest_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)

        info = AssemblyService.get_video_info(dest_path)
        uploaded.append(
            BrollSegmentResponse(
                filename=dest_path.name,
                path=str(dest_path),
                size_bytes=dest_path.stat().st_size,
                width=info.get("width"),
                height=info.get("height"),
            )
        )
    return uploaded


@router.delete("/segment/{filename}")
async def delete_segment(filename: str):
    target = settings.default_segments_dir / filename
    if not target.exists():
        raise HTTPException(status_code=404, detail=f"Segment '{filename}' not found")
    target.unlink()
    return {"message": f"Segment '{filename}' deleted successfully"}


@router.get("/voices", response_model=List[str])
async def list_voices():
    return KOKORO_VOICES

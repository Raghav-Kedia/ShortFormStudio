"""
FastAPI Router for Jobs management & WebSocket streaming.
"""
from pathlib import Path
from typing import List, Optional
import uuid
import shutil

from fastapi import APIRouter, HTTPException, UploadFile, File, WebSocket, WebSocketDisconnect, Query
from shorts_engine.config import settings
from shorts_engine.models import RenderJobConfig, CaptionVideoJobConfig, ClipJobConfig
from backend.models.api_models import (
    CreateRenderJobRequest,
    CreateCaptionJobRequest,
    CreateClipJobRequest,
    JobResponse,
)
from backend.services.job_store import job_store
from backend.services.job_queue import job_queue_manager
from backend.ws.progress import ws_manager

router = APIRouter(prefix="/api/jobs", tags=["Jobs"])


@router.get("", response_model=List[JobResponse])
async def list_jobs(limit: int = Query(default=50, ge=1, le=200), offset: int = Query(default=0, ge=0)):
    return job_store.list_jobs(limit=limit, offset=offset)


@router.get("/{job_id}", response_model=JobResponse)
async def get_job(job_id: str):
    job = job_store.get_job(job_id)
    if not job:
        raise HTTPException(status_code=404, detail=f"Job '{job_id}' not found")
    return job


@router.delete("/{job_id}")
async def delete_job(job_id: str):
    success = job_store.delete_job(job_id)
    if not success:
        raise HTTPException(status_code=404, detail=f"Job '{job_id}' not found")
    return {"message": f"Job '{job_id}' deleted successfully"}


@router.post("/render", response_model=JobResponse)
async def create_render_job(req: CreateRenderJobRequest):
    job_id = f"render_{uuid.uuid4().hex[:8]}"
    out_path = settings.default_out_dir / f"{job_id}.mp4"
    
    segments_dir = settings.default_segments_dir
    if req.segment_file:
        custom_seg = settings.default_segments_dir / req.segment_file
        if custom_seg.exists():
            segments_dir = custom_seg.parent

    config = RenderJobConfig(
        job_id=job_id,
        script_text=req.script_text,
        voice_id=req.voice_id,
        voice_speed=req.voice_speed,
        voice_lang=req.voice_lang,
        caption_style=req.caption_style,
        resolution=req.resolution,
        segments_dir=segments_dir,
        output_path=out_path,
    )

    job_queue_manager.submit_render_job(config)
    job = job_store.get_job(job_id)
    if not job:
        raise HTTPException(status_code=500, detail="Failed to initialize job")
    return job


@router.post("/upload")
async def upload_file(file: UploadFile = File(...)):
    settings.uploads_dir.mkdir(parents=True, exist_ok=True)
    safe_name = f"{uuid.uuid4().hex[:6]}_{file.filename}"
    dest_path = settings.uploads_dir / safe_name
    
    with open(dest_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)

    return {
        "filename": safe_name,
        "original_name": file.filename,
        "size": dest_path.stat().st_size,
        "path": str(dest_path),
    }


@router.post("/caption", response_model=JobResponse)
async def create_caption_job(req: CreateCaptionJobRequest):
    input_path = settings.uploads_dir / req.video_filename
    if not input_path.exists():
        raise HTTPException(status_code=404, detail=f"Uploaded file '{req.video_filename}' not found")

    job_id = f"caption_{uuid.uuid4().hex[:8]}"
    out_path = settings.default_out_dir / f"{job_id}_{input_path.name}"

    config = CaptionVideoJobConfig(
        job_id=job_id,
        video_path=input_path,
        output_path=out_path,
        device=req.device,
        caption_style=req.caption_style,
    )

    job_queue_manager.submit_caption_job(config)
    job = job_store.get_job(job_id)
    if not job:
        raise HTTPException(status_code=500, detail="Failed to initialize job")
    return job


@router.post("/clip", response_model=JobResponse)
async def create_clip_job(req: CreateClipJobRequest):
    if not req.video_filename and not req.youtube_url:
        raise HTTPException(status_code=400, detail="Either 'video_filename' or 'youtube_url' must be provided")

    input_path = None
    if req.video_filename:
        input_path = settings.uploads_dir / req.video_filename
        if not input_path.exists():
            raise HTTPException(status_code=404, detail=f"Uploaded file '{req.video_filename}' not found")

    job_id = f"clip_{uuid.uuid4().hex[:8]}"
    out_dir = settings.default_clipped_dir / job_id

    config = ClipJobConfig(
        job_id=job_id,
        video_path=input_path,
        youtube_url=req.youtube_url,
        output_dir=out_dir,
        min_duration=req.min_duration,
        max_duration=req.max_duration,
        score_threshold=req.score_threshold,
        top_n=req.top_n,
        reframe_strategy=req.reframe_strategy,
        caption_style=req.caption_style,
        device=req.device,
        gemini_model=req.gemini_model,
    )

    job_queue_manager.submit_clip_job(config)
    job = job_store.get_job(job_id)
    if not job:
        raise HTTPException(status_code=500, detail="Failed to initialize job")
    return job


ws_router = APIRouter(prefix="/ws/jobs", tags=["WebSocket"])


@ws_router.websocket("/{job_id}")
async def websocket_job_progress(websocket: WebSocket, job_id: str):
    await ws_manager.connect(websocket, job_id=job_id)
    try:
        while True:
            # Keep connection alive until client disconnects
            await websocket.receive_text()
    except WebSocketDisconnect:
        ws_manager.disconnect(websocket, job_id=job_id)


@ws_router.websocket("")
@ws_router.websocket("/")
async def websocket_global_progress(websocket: WebSocket):
    await ws_manager.connect(websocket, job_id=None)
    try:
        while True:
            await websocket.receive_text()
    except WebSocketDisconnect:
        ws_manager.disconnect(websocket, job_id=None)


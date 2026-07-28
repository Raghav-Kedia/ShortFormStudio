"""
FastAPI Router for serving & streaming rendered video files.
"""
import io
import zipfile
from pathlib import Path
from fastapi import APIRouter, HTTPException
from fastapi.responses import FileResponse, StreamingResponse
from shorts_engine.config import settings
from backend.services.job_store import job_store

router = APIRouter(prefix="/api/downloads", tags=["Downloads"])


@router.get("/zip/{job_id}")
async def download_all_zip(job_id: str):
    job = job_store.get_job(job_id)
    if not job:
        raise HTTPException(status_code=404, detail=f"Job '{job_id}' not found")

    if not job.output_files:
        raise HTTPException(status_code=404, detail=f"No output files found for job '{job_id}'")

    files_to_zip = []
    # Search for each output file
    for fname in job.output_files:
        possible_paths = [
            settings.default_out_dir / fname,
            settings.default_clipped_dir / fname,
            settings.default_clipped_dir / job_id / fname,
            settings.root_dir / fname,
            settings.default_work_dir / fname,
        ]
        found = False
        for p in possible_paths:
            if p.is_file() and p.exists():
                files_to_zip.append(p)
                found = True
                break
        if not found:
            matches = list(settings.default_clipped_dir.rglob(fname))
            if matches and matches[0].is_file():
                files_to_zip.append(matches[0])

    if not files_to_zip:
        raise HTTPException(status_code=404, detail="No output files exist on disk for zipping")

    # Create zip archive in memory
    zip_buffer = io.BytesIO()
    with zipfile.ZipFile(zip_buffer, "w", zipfile.ZIP_DEFLATED) as zf:
        for fpath in files_to_zip:
            zf.write(fpath, arcname=fpath.name)

    zip_buffer.seek(0)
    zip_filename = f"{job_id}_all_clips.zip"

    return StreamingResponse(
        zip_buffer,
        media_type="application/zip",
        headers={"Content-Disposition": f"attachment; filename={zip_filename}"},
    )


@router.get("/{filename:path}")
async def download_file(filename: str):
    # Check in output dirs
    possible_paths = [
        settings.default_out_dir / filename,
        settings.default_clipped_dir / filename,
        settings.root_dir / filename,
        settings.default_work_dir / filename,
    ]

    # Also search inside clip subdirectories if job_id folder is used
    for path in possible_paths:
        if path.is_file() and path.exists():
            return FileResponse(
                path=str(path),
                media_type="video/mp4",
                filename=path.name,
            )

    # Glob search in clipped_videos subfolders
    matches = list(settings.default_clipped_dir.rglob(filename))
    if matches and matches[0].is_file():
        return FileResponse(
            path=str(matches[0]),
            media_type="video/mp4",
            filename=matches[0].name,
        )

    raise HTTPException(status_code=404, detail=f"Requested file '{filename}' not found")

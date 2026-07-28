"""
Background Job Queue Service.
Executes CPU/GPU bound ShortsEngine pipeline tasks in a ThreadPoolExecutor.
"""
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from typing import List, Optional, Union
import uuid

from shorts_engine import ShortsPipelineEngine
from shorts_engine.models import (
    RenderJobConfig,
    CaptionVideoJobConfig,
    ClipJobConfig,
    JobProgressEvent,
    JobStage,
)
from backend.services.job_store import job_store
from backend.ws.progress import ws_manager


class JobQueueManager:
    def __init__(self, max_workers: int = 1):
        self.executor = ThreadPoolExecutor(max_workers=max_workers)
        self.engine: Optional[ShortsPipelineEngine] = None

    def initialize_engine(self):
        if self.engine is None:
            self.engine = ShortsPipelineEngine()

    def submit_render_job(self, config: RenderJobConfig) -> str:
        self.initialize_engine()
        job_id = config.job_id
        job_store.create_job(
            job_id=job_id,
            job_type="render",
            status=JobStage.PENDING,
            message="Script-to-Short job submitted",
            metadata={
                "script_text": config.script_text,
                "voice_id": config.voice_id,
            },
        )

        def _worker():
            def _progress_cb(event: JobProgressEvent):
                job_store.update_job(
                    job_id=event.job_id,
                    status=event.stage,
                    progress=event.progress,
                    message=event.message,
                    error=event.error,
                )
                ws_manager.notify_from_thread(event)

            try:
                output_path = self.engine.process_render_job(config, on_progress=_progress_cb)
                job_store.update_job(
                    job_id=job_id,
                    status=JobStage.COMPLETED,
                    progress=100.0,
                    message="Short generation completed successfully",
                    output_files=[str(output_path.name)],
                )
            except Exception as e:
                job_store.update_job(
                    job_id=job_id,
                    status=JobStage.FAILED,
                    progress=0.0,
                    message=f"Render job failed: {e}",
                    error=str(e),
                )

        self.executor.submit(_worker)
        return job_id

    def submit_caption_job(self, config: CaptionVideoJobConfig) -> str:
        self.initialize_engine()
        job_id = config.job_id
        job_store.create_job(
            job_id=job_id,
            job_type="caption",
            status=JobStage.PENDING,
            message="Auto-caption job submitted",
            metadata={
                "video_path": str(config.video_path.name),
            },
        )

        def _worker():
            def _progress_cb(event: JobProgressEvent):
                job_store.update_job(
                    job_id=event.job_id,
                    status=event.stage,
                    progress=event.progress,
                    message=event.message,
                    error=event.error,
                )
                ws_manager.notify_from_thread(event)

            try:
                output_path = self.engine.process_caption_job(config, on_progress=_progress_cb)
                job_store.update_job(
                    job_id=job_id,
                    status=JobStage.COMPLETED,
                    progress=100.0,
                    message="Auto-captioning completed successfully",
                    output_files=[str(output_path.name)],
                )
            except Exception as e:
                job_store.update_job(
                    job_id=job_id,
                    status=JobStage.FAILED,
                    progress=0.0,
                    message=f"Caption job failed: {e}",
                    error=str(e),
                )

        self.executor.submit(_worker)
        return job_id

    def submit_clip_job(self, config: ClipJobConfig) -> str:
        self.initialize_engine()
        job_id = config.job_id
        source_name = str(config.video_path.name) if config.video_path else (config.youtube_url or "YouTube Video")
        job_store.create_job(
            job_id=job_id,
            job_type="clip",
            status=JobStage.PENDING,
            message="Auto-clip extraction job submitted",
            metadata={
                "video_path": source_name,
                "reframe_strategy": config.reframe_strategy,
                "youtube_url": config.youtube_url,
            },
        )

        def _worker():
            def _progress_cb(event: JobProgressEvent):
                job_store.update_job(
                    job_id=event.job_id,
                    status=event.stage,
                    progress=event.progress,
                    message=event.message,
                    error=event.error,
                )
                ws_manager.notify_from_thread(event)

            try:
                output_paths = self.engine.process_clip_job(config, on_progress=_progress_cb)
                output_files = [str(p.name) for p in output_paths]
                job_store.update_job(
                    job_id=job_id,
                    status=JobStage.COMPLETED,
                    progress=100.0,
                    message=f"Extracted {len(output_files)} clip(s) successfully",
                    output_files=output_files,
                )
            except Exception as e:
                job_store.update_job(
                    job_id=job_id,
                    status=JobStage.FAILED,
                    progress=0.0,
                    message=f"Clip extraction failed: {e}",
                    error=str(e),
                )

        self.executor.submit(_worker)
        return job_id


job_queue_manager = JobQueueManager()

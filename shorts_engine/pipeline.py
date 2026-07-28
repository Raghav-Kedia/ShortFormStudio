"""
ShortsPipeline Engine Orchestrator.
Coordinates voice synthesis, clip selection, caption generation, and assembly
with real-time progress callback events.
"""
import uuid
from pathlib import Path
from typing import Callable, Optional, List

from shorts_engine.config import settings
from shorts_engine.models import (
    RenderJobConfig,
    CaptionVideoJobConfig,
    ClipJobConfig,
    JobStage,
    JobProgressEvent,
)
from shorts_engine.services.voice_service import VoiceService
from shorts_engine.services.caption_service import CaptionService
from shorts_engine.services.footage_service import FootageService
from shorts_engine.services.assembly_service import AssemblyService
from shorts_engine.services.clip_service import ClipService

ProgressListener = Callable[[JobProgressEvent], None]


class ShortsPipelineEngine:
    def __init__(
        self,
        voice_service: Optional[VoiceService] = None,
        caption_service: Optional[CaptionService] = None,
        footage_service: Optional[FootageService] = None,
        assembly_service: Optional[AssemblyService] = None,
        clip_service: Optional[ClipService] = None,
    ):
        self.voice_service = voice_service or VoiceService()
        self.caption_service = caption_service or CaptionService()
        self.footage_service = footage_service or FootageService()
        self.assembly_service = assembly_service or AssemblyService()
        self.clip_service = clip_service or ClipService(
            caption_service=self.caption_service,
            assembly_service=self.assembly_service,
        )

    def pre_warm(self) -> None:
        """Pre-load Kokoro TTS and Whisper caption models into memory."""
        self.voice_service.pre_warm()
        self.caption_service.pre_warm()

    def process_render_job(
        self,
        config: RenderJobConfig,
        on_progress: Optional[ProgressListener] = None,
    ) -> Path:
        """Run full script-to-video pipeline (Voice -> Footage -> Captions -> Assembly)."""
        job_id = config.job_id
        work_dir = config.work_dir or (settings.default_work_dir / job_id)
        audio_path = work_dir / "audio" / "narration.wav"
        footage_path = work_dir / "footage" / "broll.mp4"
        ass_path = work_dir / "captions" / "captions.ass"

        def _notify(stage: JobStage, progress: float, message: str, error: Optional[str] = None):
            if on_progress:
                event = JobProgressEvent(
                    job_id=job_id,
                    stage=stage,
                    progress=progress,
                    message=message,
                    error=error,
                )
                on_progress(event)

        try:
            # 1. Voiceover Synthesis
            _notify(JobStage.SYNTHESIZING_VOICE, 10.0, "Generating voiceover audio...")
            self.voice_service.synthesize(
                text=config.script_text,
                out_path=audio_path,
                voice=config.voice_id,
                speed=config.voice_speed,
                lang=config.voice_lang,
            )

            # 2. Footage Selection
            _notify(JobStage.SELECTING_FOOTAGE, 35.0, "Selecting background B-roll clip...")
            self.footage_service.select_clip(
                out_path=footage_path,
                segments_dir=config.segments_dir,
            )

            # 3. Caption Generation
            _notify(JobStage.TRANSCRIBING_CAPTIONS, 60.0, "Transcribing audio & generating captions...")
            self.caption_service.generate_ass(
                audio_path=audio_path,
                out_ass=ass_path,
                style=config.caption_style,
                play_res_x=config.resolution.width,
                play_res_y=config.resolution.height,
            )

            # 4. Video Assembly
            _notify(JobStage.ASSEMBLING_VIDEO, 85.0, "Assembling final video with hard subtitles...")
            self.assembly_service.assemble(
                footage_path=footage_path,
                audio_path=audio_path,
                ass_path=ass_path,
                out_path=config.output_path,
                width=config.resolution.width,
                height=config.resolution.height,
            )

            _notify(JobStage.COMPLETED, 100.0, f"Render completed -> {config.output_path}")
            return config.output_path

        except Exception as e:
            _notify(JobStage.FAILED, 0.0, f"Render failed: {e}", error=str(e))
            raise e
        finally:
            if not getattr(config, "keep_work_dir", False) and work_dir.exists():
                import shutil
                shutil.rmtree(work_dir, ignore_errors=True)

    def process_caption_job(
        self,
        config: CaptionVideoJobConfig,
        on_progress: Optional[ProgressListener] = None,
    ) -> Path:
        """Run video auto-captioning pipeline on an existing video file."""
        job_id = config.job_id
        work_dir = config.work_dir or (settings.default_work_dir / job_id)
        ass_path = work_dir / "captions" / "captions.ass"

        def _notify(stage: JobStage, progress: float, message: str, error: Optional[str] = None):
            if on_progress:
                event = JobProgressEvent(
                    job_id=job_id,
                    stage=stage,
                    progress=progress,
                    message=message,
                    error=error,
                )
                on_progress(event)

        try:
            _notify(JobStage.PENDING, 5.0, f"Probing video properties: {config.video_path.name}")
            info = self.assembly_service.get_video_info(config.video_path)
            width = info["width"]
            height = info["height"]

            _notify(JobStage.TRANSCRIBING_CAPTIONS, 40.0, "Transcribing video audio stream...")
            self.caption_service.generate_ass(
                audio_path=config.video_path,
                out_ass=ass_path,
                style=config.caption_style,
                play_res_x=width,
                play_res_y=height,
            )

            _notify(JobStage.ASSEMBLING_VIDEO, 80.0, "Burning animated captions into video...")
            self.assembly_service.caption_video(
                input_path=config.video_path,
                ass_path=ass_path,
                out_path=config.output_path,
            )

            _notify(JobStage.COMPLETED, 100.0, f"Completed auto-captioning -> {config.output_path}")
            return config.output_path

        except Exception as e:
            _notify(JobStage.FAILED, 0.0, f"Auto-captioning failed: {e}", error=str(e))
            raise e
        finally:
            if not getattr(config, "keep_work_dir", False) and work_dir.exists():
                import shutil
                shutil.rmtree(work_dir, ignore_errors=True)
            if config.video_path and settings.uploads_dir in config.video_path.parents and config.video_path.exists():
                try:
                    config.video_path.unlink()
                except Exception:
                    pass

    def process_clip_job(
        self,
        config: ClipJobConfig,
        on_progress: Optional[ProgressListener] = None,
    ) -> List[Path]:
        """Run auto video clipping pipeline on a long-form video file."""
        return self.clip_service.extract_clips(config, on_progress=on_progress)


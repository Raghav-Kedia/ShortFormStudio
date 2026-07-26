"""
ShortsPipeline Core Engine Package.
High-level services, models, and orchestrators for vertical video creation and auto-captioning.
"""
from shorts_engine.config import settings, PipelineSettings
from shorts_engine.models import (
    JobStage,
    CaptionStyleConfig,
    VideoResolution,
    RenderJobConfig,
    CaptionVideoJobConfig,
    ClipCandidate,
    ClipJobConfig,
    JobProgressEvent,
)
from shorts_engine.services.voice_service import VoiceService
from shorts_engine.services.caption_service import CaptionService
from shorts_engine.services.footage_service import FootageService
from shorts_engine.services.assembly_service import AssemblyService
from shorts_engine.services.clip_service import ClipService
from shorts_engine.pipeline import ShortsPipelineEngine

__all__ = [
    "settings",
    "PipelineSettings",
    "JobStage",
    "CaptionStyleConfig",
    "VideoResolution",
    "RenderJobConfig",
    "CaptionVideoJobConfig",
    "ClipCandidate",
    "ClipJobConfig",
    "JobProgressEvent",
    "VoiceService",
    "CaptionService",
    "FootageService",
    "AssemblyService",
    "ClipService",
    "ShortsPipelineEngine",
]


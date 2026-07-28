"""
API Pydantic schemas for FastAPI endpoints.
"""
from typing import List, Optional, Literal
from pydantic import BaseModel, Field
from shorts_engine.models import CaptionStyleConfig, VideoResolution, JobStage


class CreateRenderJobRequest(BaseModel):
    script_text: str = Field(..., description="Script text to generate voiceover and video for")
    voice_id: str = Field(default="af_heart", description="Kokoro voice ID")
    voice_speed: float = Field(default=1.0, ge=0.5, le=2.0)
    voice_lang: str = Field(default="en-us")
    caption_style: CaptionStyleConfig = Field(default_factory=CaptionStyleConfig)
    resolution: VideoResolution = Field(default_factory=VideoResolution)
    segment_file: Optional[str] = Field(default=None, description="Optional specific segment clip filename")


class CreateCaptionJobRequest(BaseModel):
    video_filename: str = Field(..., description="Uploaded video filename in uploads directory")
    caption_style: CaptionStyleConfig = Field(default_factory=CaptionStyleConfig)
    device: str = Field(default="cpu")


class CreateClipJobRequest(BaseModel):
    video_filename: Optional[str] = Field(default=None, description="Uploaded long-form video filename in uploads directory")
    youtube_url: Optional[str] = Field(default=None, description="Direct YouTube video URL to clip")
    min_duration: float = Field(default=30.0, ge=5.0, le=300.0)
    max_duration: float = Field(default=60.0, ge=10.0, le=300.0)
    score_threshold: int = Field(default=6, ge=1, le=10)
    top_n: Optional[int] = Field(default=None)
    reframe_strategy: Literal["fit_blur", "fit", "face", "center"] = Field(default="fit_blur")
    caption_style: CaptionStyleConfig = Field(default_factory=CaptionStyleConfig)
    device: str = Field(default="cpu")
    gemini_model: str = Field(default="gemini-3.6-flash")


class JobResponse(BaseModel):
    job_id: str
    job_type: Literal["render", "caption", "clip"]
    status: JobStage
    progress: float
    message: str
    error: Optional[str] = None
    created_at: str
    updated_at: str
    output_files: List[str] = Field(default_factory=list)
    metadata: dict = Field(default_factory=dict)


class SettingsResponse(BaseModel):
    gemini_api_key_set: bool
    default_voice: str
    kokoro_model_exists: bool
    kokoro_voices_exists: bool
    whisper_model_size: str
    nvenc_available: bool


class UpdateSettingsRequest(BaseModel):
    gemini_api_key: Optional[str] = None
    default_voice: Optional[str] = None


class BrollSegmentResponse(BaseModel):
    filename: str
    path: str
    size_bytes: int
    duration_seconds: Optional[float] = None
    width: Optional[int] = None
    height: Optional[int] = None

"""
Typed Pydantic domain models for ShortsPipeline.
Includes style settings, video configurations, job states, and event notifications.
"""
from enum import Enum
from pathlib import Path
from typing import Literal, Optional, Tuple
from pydantic import BaseModel, Field


class JobStage(str, Enum):
    PENDING = "pending"
    DOWNLOADING_YOUTUBE = "downloading_youtube"
    SYNTHESIZING_VOICE = "synthesizing_voice"
    SELECTING_FOOTAGE = "selecting_footage"
    TRANSCRIBING_CAPTIONS = "transcribing_captions"
    ANALYZING_TRANSCRIPT = "analyzing_transcript"
    EXTRACTING_CLIPS = "extracting_clips"
    REFRAMING_VIDEO = "reframing_video"
    ASSEMBLING_VIDEO = "assembling_video"
    COMPLETED = "completed"
    FAILED = "failed"


class CaptionStyleConfig(BaseModel):
    font_name: str = "Impact"
    font_size: Optional[int] = Field(default=None, description="Auto-scaled if None")
    highlight_color_ass: str = Field(
        default="&H0000D7FF&",
        description="Active word color in ASS BGR format (&H00BBGGRR&). Yellow default."
    )
    position: str = "bottom"
    vertical_pct: float = Field(default=78.0, ge=0.0, le=100.0, description="Vertical position from top (0% to 100%)")
    max_words_per_line: int = Field(default=4, ge=1, le=10)
    vertical_scale: int = Field(default=110, description="Vertical bounce stretch %")
    anim_ms: int = Field(default=60, description="Bounce animation duration in ms")
    margin_v: Optional[int] = Field(default=None, description="Custom vertical margin in px")


class VideoResolution(BaseModel):
    width: int = 1080
    height: int = 1920

    @property
    def tuple(self) -> Tuple[int, int]:
        return (self.width, self.height)


class RenderJobConfig(BaseModel):
    job_id: str
    script_text: str
    voice_id: str = "af_heart"
    voice_speed: float = 1.0
    voice_lang: str = "en-us"
    caption_style: CaptionStyleConfig = Field(default_factory=CaptionStyleConfig)
    resolution: VideoResolution = Field(default_factory=VideoResolution)
    segments_dir: Optional[Path] = None
    work_dir: Optional[Path] = None
    output_path: Path


class CaptionVideoJobConfig(BaseModel):
    job_id: str
    video_path: Path
    output_path: Path
    work_dir: Optional[Path] = None
    device: str = "cpu"
    caption_style: CaptionStyleConfig = Field(default_factory=CaptionStyleConfig)


class ClipCandidate(BaseModel):
    start: float = Field(..., description="Start timestamp in seconds")
    end: float = Field(..., description="End timestamp in seconds")
    score: int = Field(..., ge=1, le=10, description="Virality/quality score from 1 to 10")
    title: str = Field(..., description="Short descriptive title for filename")
    reason: str = Field(..., description="Explanation of why this clip was selected")


class ClipJobConfig(BaseModel):
    job_id: str
    video_path: Optional[Path] = None
    youtube_url: Optional[str] = None
    output_dir: Path
    work_dir: Optional[Path] = None
    min_duration: float = Field(default=30.0, ge=5.0, le=300.0)
    max_duration: float = Field(default=60.0, ge=10.0, le=300.0)
    score_threshold: int = Field(default=6, ge=1, le=10)
    top_n: Optional[int] = Field(default=None, description="Optional cap on number of clips returned")
    reframe_strategy: Literal["fit_blur", "fit", "face", "center"] = "fit_blur"

    resolution: VideoResolution = Field(default_factory=VideoResolution)
    caption_style: CaptionStyleConfig = Field(default_factory=CaptionStyleConfig)
    device: str = "cpu"
    gemini_model: str = "gemini-3.6-flash"


class JobProgressEvent(BaseModel):
    job_id: str
    stage: JobStage
    progress: float = Field(ge=0.0, le=100.0, description="Percentage completed (0-100)")
    message: str
    error: Optional[str] = None


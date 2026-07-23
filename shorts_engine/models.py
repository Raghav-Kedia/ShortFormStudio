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
    SYNTHESIZING_VOICE = "synthesizing_voice"
    SELECTING_FOOTAGE = "selecting_footage"
    TRANSCRIBING_CAPTIONS = "transcribing_captions"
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
    position: Literal["bottom", "middle", "center", "top"] = "bottom"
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


class JobProgressEvent(BaseModel):
    job_id: str
    stage: JobStage
    progress: float = Field(ge=0.0, le=100.0, description="Percentage completed (0-100)")
    message: str
    error: Optional[str] = None

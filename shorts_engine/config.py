"""
Configuration management for the ShortsPipeline engine.
Handles default paths, model locations, and environment settings.
"""
from pathlib import Path
from pydantic import BaseModel, Field
from dotenv import load_dotenv

# Root directory of the repository
ROOT_DIR = Path(__file__).resolve().parent.parent

# Load environment variables from .env file if present
load_dotenv(ROOT_DIR / ".env")


class PipelineSettings(BaseModel):
    root_dir: Path = ROOT_DIR
    default_work_dir: Path = ROOT_DIR / "_work"
    default_out_dir: Path = ROOT_DIR / "final"
    default_clipped_dir: Path = ROOT_DIR / "clipped_videos"
    default_segments_dir: Path = ROOT_DIR / "clips" / "segments"
    db_path: Path = ROOT_DIR / "jobs.db"
    uploads_dir: Path = ROOT_DIR / "uploads"
    
    # Kokoro TTS model default binary locations
    kokoro_model_path: Path = ROOT_DIR / "kokoro-v1.0.onnx"
    kokoro_voices_path: Path = ROOT_DIR / "voices-v1.0.bin"
    default_voice: str = "af_heart"
    
    # Whisper settings
    whisper_model_size: str = "small"
    whisper_default_device: str = "cpu"
    whisper_compute_type: str = "int8"

    # Clipping & Gemini settings
    default_gemini_model: str = "gemini-3.6-flash"
    clip_min_duration: float = 30.0
    clip_max_duration: float = 60.0
    clip_score_threshold: int = 6
    clip_top_n: int | None = None


settings = PipelineSettings()


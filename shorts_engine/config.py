"""
Configuration management for the ShortsPipeline engine.
Handles default paths, model locations, and environment settings.
"""
from pathlib import Path
from pydantic import BaseModel, Field

# Root directory of the repository
ROOT_DIR = Path(__file__).resolve().parent.parent


class PipelineSettings(BaseModel):
    root_dir: Path = ROOT_DIR
    default_work_dir: Path = ROOT_DIR / "_work"
    default_out_dir: Path = ROOT_DIR / "final"
    default_segments_dir: Path = ROOT_DIR / "clips" / "segments"
    
    # Kokoro TTS model default binary locations
    kokoro_model_path: Path = ROOT_DIR / "kokoro-v1.0.onnx"
    kokoro_voices_path: Path = ROOT_DIR / "voices-v1.0.bin"
    default_voice: str = "af_heart"
    
    # Whisper settings
    whisper_model_size: str = "small"
    whisper_default_device: str = "cpu"
    whisper_compute_type: str = "int8"


settings = PipelineSettings()

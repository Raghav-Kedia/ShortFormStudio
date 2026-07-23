"""
Voice Synthesis Service using Kokoro-82M ONNX.
Manages TTS model loading, execution on CPU, and output audio rendering.
"""
from pathlib import Path
from typing import Optional
import soundfile as sf
from kokoro_onnx import Kokoro

from shorts_engine.config import settings


class VoiceService:
    # Class-level model cache keyed by (model_path, voices_path)
    _model_cache: dict = {}

    def __init__(
        self,
        model_path: Optional[Path] = None,
        voices_path: Optional[Path] = None,
    ):
        self.model_path = Path(model_path) if model_path else settings.kokoro_model_path
        self.voices_path = Path(voices_path) if voices_path else settings.kokoro_voices_path

    def _get_model(self) -> Kokoro:
        cache_key = (str(self.model_path.resolve()), str(self.voices_path.resolve()))
        if cache_key not in self._model_cache:
            if not self.model_path.exists():
                raise FileNotFoundError(
                    f"Kokoro model ONNX file not found at: {self.model_path}. "
                    "Download it from kokoro-onnx release releases/download/model-files-v1.0/kokoro-v1.0.onnx"
                )
            if not self.voices_path.exists():
                raise FileNotFoundError(
                    f"Kokoro voices binary file not found at: {self.voices_path}. "
                    "Download it from kokoro-onnx release releases/download/model-files-v1.0/voices-v1.0.bin"
                )
            self._model_cache[cache_key] = Kokoro(str(self.model_path), str(self.voices_path))
        return self._model_cache[cache_key]

    def pre_warm(self) -> None:
        """Pre-load Kokoro TTS model into memory ahead of time."""
        self._get_model()

    def synthesize(
        self,
        text: str,
        out_path: Path | str,
        voice: str = settings.default_voice,
        speed: float = 1.0,
        lang: str = "en-us",
    ) -> Path:
        """Render script narration text to a WAV audio file."""
        out_path = Path(out_path)
        model = self._get_model()
        samples, sample_rate = model.create(text, voice=voice, speed=speed, lang=lang)

        out_path.parent.mkdir(parents=True, exist_ok=True)
        sf.write(str(out_path), samples, sample_rate)
        return out_path


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description="Render a script text file to audio using VoiceService")
    parser.add_argument("script_file", type=Path)
    parser.add_argument("out_file", type=Path)
    parser.add_argument("--voice", default=settings.default_voice)
    args = parser.parse_args()

    text = args.script_file.read_text(encoding="utf-8").strip()
    service = VoiceService()
    path = service.synthesize(text, args.out_file, voice=args.voice)
    print(f"Wrote audio -> {path}")


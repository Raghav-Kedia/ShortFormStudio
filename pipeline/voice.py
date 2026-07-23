"""
Text -> voiceover using Kokoro-82M (Apache 2.0, commercial-safe).
Runs entirely on CPU -- deliberately kept off the GPU so the 4GB VRAM
budget stays free for FFmpeg's NVENC encode step later in the pipeline.
"""
import argparse
from pathlib import Path

from kokoro_onnx import Kokoro

# Default preset voice. See kokoro-onnx docs for the full list of ~54 voices;
# pick one that fits your channel's tone and keep it consistent across videos.
DEFAULT_VOICE = "af_heart"

_kokoro = None


def _get_model() -> Kokoro:
    global _kokoro
    if _kokoro is None:
        # These two files are NOT bundled with pip -- download them once and
        # place them in the same folder you run run_batch.py from:
        #   curl -L -o kokoro-v1.0.onnx https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/kokoro-v1.0.onnx
        #   curl -L -o voices-v1.0.bin https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/voices-v1.0.bin
        # You can use the int8 model here (88MB) instead of the default f32 one
        # (310MB) -- loads faster on CPU with negligible quality difference,
        # which matters more since this runs on CPU, not the GPU. 
        _kokoro = Kokoro("kokoro-v1.0.onnx", "voices-v1.0.bin")
    return _kokoro


def script_to_audio(text: str, out_path: Path, voice: str = DEFAULT_VOICE) -> Path:
    """Render a script's narration text to a WAV file."""
    model = _get_model()
    samples, sample_rate = model.create(text, voice=voice, speed=1.0, lang="en-us")

    import soundfile as sf
    out_path.parent.mkdir(parents=True, exist_ok=True)
    sf.write(str(out_path), samples, sample_rate)
    return out_path


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Render a script file to audio")
    parser.add_argument("script_file", type=Path)
    parser.add_argument("out_file", type=Path)
    parser.add_argument("--voice", default=DEFAULT_VOICE)
    args = parser.parse_args()

    text = args.script_file.read_text(encoding="utf-8").strip()
    path = script_to_audio(text, args.out_file, voice=args.voice)
    print(f"Wrote {path}")

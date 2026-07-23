"""
Combine footage + voiceover + burned-in captions into a final 9:16 short,
using the GTX 1650's NVENC hardware encoder. This is the one stage that
actually wants the GPU -- NVENC is a separate hardware block from the CUDA
cores, so it doesn't compete with VRAM the way a model would.

Falls back to the CPU encoder (libx264) automatically if NVENC isn't
available, so the pipeline still works on a machine without an NVIDIA GPU.
"""
import argparse
import subprocess
from functools import lru_cache
from pathlib import Path


@lru_cache(maxsize=1)
def _nvenc_available() -> bool:
    try:
        out = subprocess.run(
            ["ffmpeg", "-hide_banner", "-encoders"],
            capture_output=True, text=True, timeout=10,
        )
        return "h264_nvenc" in out.stdout
    except FileNotFoundError:
        return False


def assemble(
    footage_path: Path,
    audio_path: Path,
    ass_path: Path,
    out_path: Path,
    width: int = 1080,
    height: int = 1920,
) -> Path:
    out_path.parent.mkdir(parents=True, exist_ok=True)
    use_nvenc = _nvenc_available()
    encoder = ["-c:v", "h264_nvenc", "-preset", "p1", "-rc", "vbr", "-cq", "23"] \
        if use_nvenc else \
        ["-c:v", "libx264", "-preset", "veryfast", "-crf", "23"]

    # Crop/scale footage to 9:16, loop it to cover the audio length, burn in
    # the ASS captions as hard subtitles, and mux with the voiceover track.
    ass_escaped = str(ass_path.resolve()).replace("\\", "/").replace(":", r"\:")
    vf = (
        f"scale={width}:{height}:force_original_aspect_ratio=increase:flags=fast_bilinear,"
        f"crop={width}:{height},"
        f"subtitles='{ass_escaped}'"
    )

    cmd = [
        "ffmpeg", "-y",
        "-threads", "0",
        "-stream_loop", "-1", "-i", str(footage_path),
        "-i", str(audio_path),
        "-vf", vf,
        "-map", "0:v:0", "-map", "1:a:0",
        "-shortest",
        *encoder,
        "-c:a", "aac", "-b:a", "128k",
        str(out_path),
    ]

    try:
        subprocess.run(cmd, check=True)
    except subprocess.CalledProcessError:
        if not use_nvenc:
            raise  # already on CPU encoder, nothing left to fall back to
        # NVENC was listed as present but failed at runtime -- typically an
        # outdated NVIDIA driver (h264_nvenc needs a fairly recent driver
        # version). Retry once on the CPU encoder so the batch doesn't stall.
        print("NVENC failed at runtime (likely an outdated NVIDIA driver) "
              "-- retrying this video with CPU encoding (libx264)...")
        cpu_cmd = [
            "ffmpeg", "-y",
            "-threads", "0",
            "-stream_loop", "-1", "-i", str(footage_path),
            "-i", str(audio_path),
            "-vf", vf,
            "-map", "0:v:0", "-map", "1:a:0",
            "-shortest",
            "-c:v", "libx264", "-preset", "veryfast", "-crf", "23",
            "-c:a", "aac", "-b:a", "128k",
            str(out_path),
        ]
        subprocess.run(cpu_cmd, check=True)
    return out_path


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Assemble a final short with FFmpeg")
    parser.add_argument("footage", type=Path)
    parser.add_argument("audio", type=Path)
    parser.add_argument("ass", type=Path)
    parser.add_argument("out", type=Path)
    args = parser.parse_args()

    path = assemble(args.footage, args.audio, args.ass, args.out)
    print(f"Wrote {path}")

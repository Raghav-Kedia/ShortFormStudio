"""
FFmpeg Assembly & Video Encoding Service.
Probes media streams, detects NVENC GPU encoder, and renders hard-captioned 9:16 videos.
"""
import json
import subprocess
from functools import lru_cache
from pathlib import Path
from typing import Dict, Any


class AssemblyService:
    @staticmethod
    def get_video_info(video_path: Path) -> Dict[str, Any]:
        """Probe width, height, duration, and audio presence via ffprobe."""
        cmd = [
            "ffprobe", "-v", "quiet", "-print_format", "json",
            "-show_streams", "-show_format", str(video_path)
        ]
        try:
            res = subprocess.run(cmd, capture_output=True, text=True, check=True)
            data = json.loads(res.stdout)
        except (subprocess.CalledProcessError, json.JSONDecodeError, FileNotFoundError):
            return {"width": 1080, "height": 1920, "has_audio": True}

        width = 1080
        height = 1920
        has_audio = False

        for stream in data.get("streams", []):
            if stream.get("codec_type") == "video":
                width = int(stream.get("width", width))
                height = int(stream.get("height", height))
            elif stream.get("codec_type") == "audio":
                has_audio = True

        return {
            "width": width,
            "height": height,
            "has_audio": has_audio,
        }

    @staticmethod
    @lru_cache(maxsize=1)
    def nvenc_available() -> bool:
        """Check if NVIDIA h264_nvenc encoder is supported by installed FFmpeg."""
        try:
            out = subprocess.run(
                ["ffmpeg", "-hide_banner", "-encoders"],
                capture_output=True, text=True, timeout=10,
            )
            return "h264_nvenc" in out.stdout
        except FileNotFoundError:
            return False

    @classmethod
    def assemble(
        cls,
        footage_path: Path,
        audio_path: Path,
        ass_path: Path,
        out_path: Path,
        width: int = 1080,
        height: int = 1920,
    ) -> Path:
        """Combine video footage + audio track + ASS captions into final vertical short."""
        out_path.parent.mkdir(parents=True, exist_ok=True)
        use_nvenc = cls.nvenc_available()
        encoder = ["-c:v", "h264_nvenc", "-preset", "p1", "-rc", "vbr", "-cq", "23"] \
            if use_nvenc else \
            ["-c:v", "libx264", "-preset", "veryfast", "-crf", "23"]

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
                raise
            # Fallback to CPU encoder if NVENC fails at runtime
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

    @classmethod
    def caption_video(
        cls,
        input_path: Path,
        ass_path: Path,
        out_path: Path,
    ) -> Path:
        """Burn ASS captions onto existing video keeping original dimensions."""
        out_path.parent.mkdir(parents=True, exist_ok=True)
        use_nvenc = cls.nvenc_available()
        encoder = ["-c:v", "h264_nvenc", "-preset", "p1", "-rc", "vbr", "-cq", "23"] \
            if use_nvenc else \
            ["-c:v", "libx264", "-preset", "veryfast", "-crf", "23"]

        ass_escaped = str(ass_path.resolve()).replace("\\", "/").replace(":", r"\:")
        vf = f"subtitles='{ass_escaped}'"

        cmd = [
            "ffmpeg", "-y",
            "-threads", "0",
            "-i", str(input_path),
            "-vf", vf,
            "-c:a", "copy",
            *encoder,
            str(out_path),
        ]

        try:
            subprocess.run(cmd, check=True)
        except subprocess.CalledProcessError:
            if not use_nvenc:
                # Retry audio copy fallback
                fallback_cmd = [
                    "ffmpeg", "-y",
                    "-threads", "0",
                    "-i", str(input_path),
                    "-vf", vf,
                    "-c:a", "aac", "-b:a", "192k",
                    "-c:v", "libx264", "-preset", "veryfast", "-crf", "23",
                    str(out_path),
                ]
                subprocess.run(fallback_cmd, check=True)
                return out_path

            # Retry with CPU encoder
            cpu_cmd = [
                "ffmpeg", "-y",
                "-threads", "0",
                "-i", str(input_path),
                "-vf", vf,
                "-c:a", "copy",
                "-c:v", "libx264", "-preset", "veryfast", "-crf", "23",
                str(out_path),
            ]
            try:
                subprocess.run(cpu_cmd, check=True)
            except subprocess.CalledProcessError:
                fallback_cmd = [
                    "ffmpeg", "-y",
                    "-threads", "0",
                    "-i", str(input_path),
                    "-vf", vf,
                    "-c:a", "aac", "-b:a", "192k",
                    "-c:v", "libx264", "-preset", "veryfast", "-crf", "23",
                    str(out_path),
                ]
        return out_path


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description="Assemble a final short using AssemblyService")
    parser.add_argument("footage", type=Path)
    parser.add_argument("audio", type=Path)
    parser.add_argument("ass", type=Path)
    parser.add_argument("out", type=Path)
    args = parser.parse_args()

    service = AssemblyService()
    path = service.assemble(args.footage, args.audio, args.ass, args.out)
    print(f"Wrote assembled video -> {path}")


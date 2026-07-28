"""
Video Splitting Service using FFmpeg segment stream copy.
Splits long videos into fixed-duration segment clips without re-encoding.
"""
import subprocess
from pathlib import Path
from typing import List, Optional

from shorts_engine.config import settings
from shorts_engine.services.assembly_service import AssemblyService


class SplitService:
    def __init__(self, default_output_dir: Optional[Path] = None):
        self.default_output_dir = default_output_dir or settings.default_segments_dir

    def split_video(
        self,
        input_video: Path | str,
        segment_duration: int = 60,
        output_dir: Optional[Path | str] = None,
    ) -> List[Path]:
        """Split a long video into fixed-duration segments without re-encoding."""
        input_path = Path(input_video).resolve()
        if not input_path.exists():
            raise FileNotFoundError(f"Input video file not found: {input_path}")

        out_dir = Path(output_dir) if output_dir else self.default_output_dir
        out_dir.mkdir(parents=True, exist_ok=True)

        stem = input_path.stem
        ext = input_path.suffix or ".mp4"
        output_pattern = out_dir / f"{stem}_%03d{ext}"

        cmd = [
            "ffmpeg", "-y",
            "-i", str(input_path),
            "-c", "copy",
            "-map", "0",
            "-f", "segment",
            "-segment_time", str(segment_duration),
            "-reset_timestamps", "1",
            str(output_pattern),
        ]

        try:
            subprocess.run(cmd, check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        except subprocess.CalledProcessError as e:
            raise RuntimeError(f"FFmpeg split failed: {e.stderr.decode('utf-8', errors='ignore')}") from e

        # Gather created segment files
        pattern_glob = f"{stem}_*{ext}"
        created_files = sorted(list(out_dir.glob(pattern_glob)))
        return created_files


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description="Split a long video into segment clips")
    parser.add_argument("input_video", type=Path)
    parser.add_argument("-d", "--duration", type=int, default=60)
    parser.add_argument("-o", "--output", type=Path, default=None)
    args = parser.parse_args()

    service = SplitService()
    files = service.split_video(args.input_video, args.duration, args.output)
    print(f"Created {len(files)} segment(s):")
    for f in files:
        print(f" - {f}")

import argparse
import subprocess
from pathlib import Path


def split_video(input_video, segment_duration, output_dir):
    input_path = Path(input_video)

    if not input_path.exists():
        raise FileNotFoundError(f"Input video not found: {input_video}")

    output_path = Path(output_dir)
    output_path.mkdir(parents=True, exist_ok=True)

    output_pattern = output_path / f"{input_path.stem}_%03d{input_path.suffix}"

    cmd = [
        "ffmpeg",
        "-i", str(input_path),
        "-c", "copy",               # No re-encoding (fast)
        "-map", "0",
        "-f", "segment",
        "-segment_time", str(segment_duration),
        "-reset_timestamps", "1",
        str(output_pattern)
    ]

    print("Running:")
    print(" ".join(cmd))

    subprocess.run(cmd, check=True)

    print(f"Video split into {segment_duration}-second segments.")
    print(f"Output directory: {output_path.resolve()}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Split video into fixed-length segments.")
    parser.add_argument("input_video", help="Path to input video")
    parser.add_argument(
        "-d",
        "--duration",
        type=int,
        required=True,
        help="Segment duration in seconds"
    )
    parser.add_argument(
        "-o",
        "--output",
        default="segments",
        help="Output directory (default: segments)"
    )

    args = parser.parse_args()

    split_video(args.input_video, args.duration, args.output)
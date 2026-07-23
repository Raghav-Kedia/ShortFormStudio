"""
Video Auto-Captioning CLI & Orchestrator

Takes a normal video (or folder of videos) and generates hard-coded, word-level animated ASS captions.
Supports both single file inputs and batch directory operations, with configurable caption placement (bottom, middle, top).

Usage:
    # Single video file
    python caption_video.py path/to/video.mp4 --out-dir captioned_videos
    python caption_video.py path/to/video.mp4 --out captioned_videos/output.mp4 --position middle

    # Batch folder of videos
    python caption_video.py path/to/videos_folder --out-dir captioned_videos --position top
    python caption_video.py --input-dir path/to/videos_folder --out-dir captioned_videos
"""
import argparse
import sys
from pathlib import Path

from pipeline.assemble import get_video_info, caption_video
from pipeline.captions import audio_to_ass

SUPPORTED_EXTENSIONS = {".mp4", ".mov", ".avi", ".mkv", ".webm", ".m4v"}


def process_single_video(
    video_path: Path,
    out_path: Path,
    work_dir: Path,
    device: str = "cpu",
    position: str = "bottom",
    font_name: str = "Impact",
    font_size: int | None = None,
    highlight_color_ass: str = "&H0000D7FF&",
    max_words_per_line: int = 4,
    margin_v: int | None = None,
) -> Path:
    if not video_path.exists():
        raise FileNotFoundError(f"Input video file not found: {video_path}")

    stem = video_path.stem
    ass_path = work_dir / "captions" / f"{stem}.ass"

    print(f"[{stem}] Probing video properties...")
    info = get_video_info(video_path)
    width = info["width"]
    height = info["height"]
    has_audio = info["has_audio"]

    if not has_audio:
        print(f"[{stem}] WARNING: Video does not appear to contain an audio stream. Captions may be empty.")

    # Calculate smart default font size based on video height if not explicitly provided
    if font_size is None:
        font_size = max(24, int(min(width, height) * 0.08))

    print(f"[{stem}] Transcribing audio and generating ASS captions (position={position})...")
    audio_to_ass(
        audio_path=video_path,
        out_ass=ass_path,
        device=device,
        max_words_per_line=max_words_per_line,
        font_name=font_name,
        font_size=font_size,
        highlight_color_ass=highlight_color_ass,
        play_res_x=width,
        play_res_y=height,
        position=position,
        margin_v=margin_v,
    )

    print(f"[{stem}] Burning captions onto video...")
    caption_video(input_path=video_path, ass_path=ass_path, out_path=out_path)

    print(f"[{stem}] Completed -> {out_path}")
    return out_path


def main():
    parser = argparse.ArgumentParser(
        description="Auto-caption normal video files (single file or batch directory)"
    )
    parser.add_argument(
        "input_pos",
        nargs="?",
        type=Path,
        help="Path to an input video file or folder of videos"
    )
    parser.add_argument(
        "--input", "-i",
        type=Path,
        help="Path to an input video file or folder of videos"
    )
    parser.add_argument(
        "--input-dir",
        type=Path,
        help="Path to a directory containing video files for batch processing"
    )
    parser.add_argument(
        "--out-dir", "-o",
        type=Path,
        default=Path("captioned_videos"),
        help="Destination directory for captioned videos (default: captioned_videos)"
    )
    parser.add_argument(
        "--out",
        type=Path,
        help="Specific output file path (valid for single-file input mode only)"
    )
    parser.add_argument(
        "--work-dir",
        type=Path,
        default=Path("_work"),
        help="Temporary directory for intermediate caption ASS files"
    )
    parser.add_argument(
        "--position",
        choices=["bottom", "middle", "center", "top"],
        default="bottom",
        help="Vertical position of captions on screen: bottom, middle/center, or top (default: bottom)"
    )
    parser.add_argument(
        "--device",
        choices=["cpu", "cuda"],
        default="cpu",
        help="Device for whisper transcription model (default: cpu)"
    )
    parser.add_argument(
        "--font-name",
        default="Impact",
        help="Font family name for captions (default: Impact)"
    )
    parser.add_argument(
        "--font-size",
        type=int,
        default=None,
        help="Font size in pixels (default: auto-scaled based on video resolution)"
    )
    parser.add_argument(
        "--highlight-color",
        default="&H0000D7FF&",
        help="Active word highlight color in ASS BGR format (default: yellow &H0000D7FF&)"
    )
    parser.add_argument(
        "--max-words-per-line",
        type=int,
        default=4,
        help="Maximum words displayed per subtitle line (default: 4)"
    )
    parser.add_argument(
        "--margin-v",
        type=int,
        default=None,
        help="Custom vertical margin in pixels"
    )

    args = parser.parse_args()

    # Determine input source
    input_target = args.input_pos or args.input or args.input_dir
    if not input_target:
        parser.print_help()
        print("\nError: Please specify an input video file or input directory.")
        sys.exit(1)

    input_target = Path(input_target)

    if not input_target.exists():
        print(f"Error: Specified input path does not exist: {input_target}")
        sys.exit(1)

    # Single file mode
    if input_target.is_file():
        if input_target.suffix.lower() not in SUPPORTED_EXTENSIONS:
            print(f"Warning: {input_target.suffix} is not in standard video extensions {SUPPORTED_EXTENSIONS}. Proceeding anyway...")

        if args.out:
            out_path = args.out
        else:
            args.out_dir.mkdir(parents=True, exist_ok=True)
            out_path = args.out_dir / input_target.name

        try:
            process_single_video(
                video_path=input_target,
                out_path=out_path,
                work_dir=args.work_dir,
                device=args.device,
                position=args.position,
                font_name=args.font_name,
                font_size=args.font_size,
                highlight_color_ass=args.highlight_color,
                max_words_per_line=args.max_words_per_line,
                margin_v=args.margin_v,
            )
        except Exception as e:
            print(f"FAILED: {e}")
            sys.exit(1)

    # Batch directory mode
    elif input_target.is_dir():
        if args.out:
            print("Error: --out parameter cannot be used when input is a directory. Use --out-dir instead.")
            sys.exit(1)

        video_files = sorted([
            p for p in input_target.rglob("*")
            if p.is_file() and p.suffix.lower() in SUPPORTED_EXTENSIONS
        ])

        if not video_files:
            print(f"No supported video files ({', '.join(SUPPORTED_EXTENSIONS)}) found in directory: {input_target}")
            sys.exit(1)

        print(f"Found {len(video_files)} video file(s) in {input_target} to process.")
        args.out_dir.mkdir(parents=True, exist_ok=True)

        failures = []
        for idx, v_path in enumerate(video_files, start=1):
            # Maintain relative directory structure if subfolders exist
            try:
                rel_path = v_path.relative_to(input_target)
                out_path = args.out_dir / rel_path
            except ValueError:
                out_path = args.out_dir / v_path.name

            print(f"\n--- [{idx}/{len(video_files)}] Processing {v_path.name} ---")
            try:
                process_single_video(
                    video_path=v_path,
                    out_path=out_path,
                    work_dir=args.work_dir,
                    device=args.device,
                    position=args.position,
                    font_name=args.font_name,
                    font_size=args.font_size,
                    highlight_color_ass=args.highlight_color,
                    max_words_per_line=args.max_words_per_line,
                    margin_v=args.margin_v,
                )
            except Exception as e:
                print(f"[{v_path.name}] FAILED: {e}")
                failures.append(v_path.name)

        print(f"\n==========================================")
        print(f"Batch Processing Complete: {len(video_files) - len(failures)}/{len(video_files)} succeeded.")
        if failures:
            print(f"Failed files: {', '.join(failures)}")
        print(f"Output directory: {args.out_dir.resolve()}")


if __name__ == "__main__":
    main()

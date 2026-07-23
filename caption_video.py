"""
Video Auto-Captioning CLI using shorts_engine.ShortsPipelineEngine.
"""
import argparse
import sys
from pathlib import Path

from shorts_engine import (
    ShortsPipelineEngine,
    CaptionVideoJobConfig,
    CaptionStyleConfig,
    JobProgressEvent,
)

SUPPORTED_EXTENSIONS = {".mp4", ".mov", ".avi", ".mkv", ".webm", ".m4v"}


def print_progress(event: JobProgressEvent):
    print(f"[{event.job_id}] [{event.progress:5.1f}%] {event.stage.value.upper()}: {event.message}")


def process_single_video(
    engine: ShortsPipelineEngine,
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
    config = CaptionVideoJobConfig(
        job_id=stem,
        video_path=video_path,
        output_path=out_path,
        work_dir=work_dir / stem,
        device=device,
        caption_style=CaptionStyleConfig(
            font_name=font_name,
            font_size=font_size,
            highlight_color_ass=highlight_color_ass,
            position=position,
            max_words_per_line=max_words_per_line,
            margin_v=margin_v,
        ),
    )

    return engine.process_caption_job(config, on_progress=print_progress)


def main():
    parser = argparse.ArgumentParser(
        description="Auto-caption normal video files using ShortsPipeline engine"
    )
    parser.add_argument("input_pos", nargs="?", type=Path, help="Path to video file or folder")
    parser.add_argument("--input", "-i", type=Path, help="Path to video file or folder")
    parser.add_argument("--input-dir", type=Path, help="Directory containing videos for batch processing")
    parser.add_argument("--out-dir", "-o", type=Path, default=Path("captioned_videos"))
    parser.add_argument("--out", type=Path, help="Specific output file path")
    parser.add_argument("--work-dir", type=Path, default=Path("_work"))
    parser.add_argument("--position", choices=["bottom", "middle", "center", "top"], default="bottom")
    parser.add_argument("--device", choices=["cpu", "cuda"], default="cpu")
    parser.add_argument("--font-name", default="Impact")
    parser.add_argument("--font-size", type=int, default=None)
    parser.add_argument("--highlight-color", default="&H0000D7FF&")
    parser.add_argument("--max-words-per-line", type=int, default=4)
    parser.add_argument("--margin-v", type=int, default=None)

    args = parser.parse_args()

    input_target = args.input_pos or args.input or args.input_dir
    if not input_target:
        parser.print_help()
        print("\nError: Please specify an input video file or input directory.")
        sys.exit(1)

    input_target = Path(input_target)
    if not input_target.exists():
        print(f"Error: Specified input path does not exist: {input_target}")
        sys.exit(1)

    engine = ShortsPipelineEngine()

    if input_target.is_file():
        if args.out:
            out_path = args.out
        else:
            args.out_dir.mkdir(parents=True, exist_ok=True)
            out_path = args.out_dir / input_target.name

        try:
            process_single_video(
                engine=engine,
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

    elif input_target.is_dir():
        if args.out:
            print("Error: --out parameter cannot be used when input is a directory. Use --out-dir instead.")
            sys.exit(1)

        video_files = sorted([
            p for p in input_target.rglob("*")
            if p.is_file() and p.suffix.lower() in SUPPORTED_EXTENSIONS
        ])

        if not video_files:
            print(f"No supported video files found in directory: {input_target}")
            sys.exit(1)

        print(f"Found {len(video_files)} video file(s) in {input_target} to process.")
        args.out_dir.mkdir(parents=True, exist_ok=True)

        failures = []
        for idx, v_path in enumerate(video_files, start=1):
            try:
                rel_path = v_path.relative_to(input_target)
                out_path = args.out_dir / rel_path
            except ValueError:
                out_path = args.out_dir / v_path.name

            print(f"\n--- [{idx}/{len(video_files)}] Processing {v_path.name} ---")
            try:
                process_single_video(
                    engine=engine,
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


if __name__ == "__main__":
    main()

"""
Auto Content Clipping CLI using shorts_engine.ShortsPipelineEngine.
Extracts viral 9:16 short clips from a long-form video input.
"""
import argparse
import sys
from pathlib import Path
from typing import List

from shorts_engine import (
    ShortsPipelineEngine,
    ClipJobConfig,
    CaptionStyleConfig,
    JobProgressEvent,
)

SUPPORTED_EXTENSIONS = {".mp4", ".mov", ".avi", ".mkv", ".webm", ".m4v"}


def print_progress(event: JobProgressEvent):
    print(f"[{event.job_id}] [{event.progress:5.1f}%] {event.stage.value.upper()}: {event.message}")


def process_single_video(
    engine: ShortsPipelineEngine,
    video_path: Path,
    out_dir: Path,
    work_dir: Path,
    min_duration: float = 30.0,
    max_duration: float = 60.0,
    score_threshold: int = 6,
    top_n: int | None = None,
    reframe_strategy: str = "fit_blur",
    device: str = "cpu",
    gemini_model: str = "gemini-3.6-flash",
    position: str = "bottom",
    font_name: str = "Impact",
    font_size: int | None = None,
    highlight_color_ass: str = "&H0000D7FF&",
    max_words_per_line: int = 4,
    margin_v: int | None = None,
) -> List[Path]:
    if not video_path.exists():
        raise FileNotFoundError(f"Input video file not found: {video_path}")

    stem = video_path.stem
    config = ClipJobConfig(
        job_id=stem,
        video_path=video_path,
        output_dir=out_dir,
        work_dir=work_dir / stem,
        min_duration=min_duration,
        max_duration=max_duration,
        score_threshold=score_threshold,
        top_n=top_n,
        reframe_strategy=reframe_strategy,
        device=device,
        gemini_model=gemini_model,
        caption_style=CaptionStyleConfig(
            font_name=font_name,
            font_size=font_size,
            highlight_color_ass=highlight_color_ass,
            position=position,
            max_words_per_line=max_words_per_line,
            margin_v=margin_v,
        ),
    )

    return engine.process_clip_job(config, on_progress=print_progress)


def main():
    parser = argparse.ArgumentParser(
        description="Extract and smart-reframe viral shorts from long-form video using ShortsPipeline"
    )
    parser.add_argument("input_pos", nargs="?", type=Path, help="Path to input video file or folder")
    parser.add_argument("--input", "-i", type=Path, help="Path to input video file or folder")
    parser.add_argument("--out-dir", "-o", type=Path, default=Path("clipped_videos"))
    parser.add_argument("--work-dir", type=Path, default=Path("_work"))
    parser.add_argument("--min-duration", type=float, default=30.0, help="Minimum clip duration in seconds")
    parser.add_argument("--max-duration", type=float, default=60.0, help="Maximum clip duration in seconds")
    parser.add_argument("--score-threshold", type=int, default=6, help="Minimum Gemini virality score (1-10)")
    parser.add_argument("--top-n", type=int, default=None, help="Optional max cap on number of clips extracted")
    parser.add_argument("--reframe", choices=["fit_blur", "fit", "face", "center"], default="fit_blur", help="Reframe layout: fit_blur (default), fit, face, center")

    parser.add_argument("--device", choices=["cpu", "cuda"], default="cpu", help="Whisper transcription device")
    parser.add_argument("--gemini-model", default="gemini-3.6-flash", help="Gemini API model for scoring")
    parser.add_argument("--position", choices=["bottom", "middle", "center", "top"], default="bottom")
    parser.add_argument("--font-name", default="Impact")
    parser.add_argument("--font-size", type=int, default=None)
    parser.add_argument("--highlight-color", default="&H0000D7FF&")
    parser.add_argument("--max-words-per-line", type=int, default=4)
    parser.add_argument("--margin-v", type=int, default=550)

    args = parser.parse_args()

    input_target = args.input_pos or args.input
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
        try:
            clips = process_single_video(
                engine=engine,
                video_path=input_target,
                out_dir=args.out_dir,
                work_dir=args.work_dir,
                min_duration=args.min_duration,
                max_duration=args.max_duration,
                score_threshold=args.score_threshold,
                top_n=args.top_n,
                reframe_strategy=args.reframe,
                device=args.device,
                gemini_model=args.gemini_model,
                position=args.position,
                font_name=args.font_name,
                font_size=args.font_size,
                highlight_color_ass=args.highlight_color,
                max_words_per_line=args.max_words_per_line,
                margin_v=args.margin_v,
            )
            print(f"\nExtracted {len(clips)} clip(s):")
            for c in clips:
                print(f"  - {c}")
        except Exception as e:
            print(f"FAILED: {e}")
            sys.exit(1)

    elif input_target.is_dir():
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
            print(f"\n--- [{idx}/{len(video_files)}] Processing {v_path.name} ---")
            try:
                process_single_video(
                    engine=engine,
                    video_path=v_path,
                    out_dir=args.out_dir,
                    work_dir=args.work_dir,
                    min_duration=args.min_duration,
                    max_duration=args.max_duration,
                    score_threshold=args.score_threshold,
                    top_n=args.top_n,
                    reframe_strategy=args.reframe,
                    device=args.device,
                    gemini_model=args.gemini_model,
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
        print(f"Batch Auto-Clipping Complete: {len(video_files) - len(failures)}/{len(video_files)} succeeded.")
        if failures:
            print(f"Failed files: {', '.join(failures)}")


if __name__ == "__main__":
    main()

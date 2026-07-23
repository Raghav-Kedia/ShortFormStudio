"""
Batch orchestrator using shorts_engine.ShortsPipelineEngine.
Turns a folder of script .txt files into finished, captioned vertical videos.
"""
import argparse
import uuid
from pathlib import Path

from shorts_engine import (
    ShortsPipelineEngine,
    RenderJobConfig,
    CaptionStyleConfig,
    VideoResolution,
    JobProgressEvent,
)


def print_progress(event: JobProgressEvent):
    print(f"[{event.job_id}] [{event.progress:5.1f}%] {event.stage.value.upper()}: {event.message}")


def process_one(
    engine: ShortsPipelineEngine,
    script_path: Path,
    work_dir: Path,
    out_dir: Path
) -> Path:
    stem = script_path.stem
    narration_text = script_path.read_text(encoding="utf-8").strip()
    out_path = out_dir / f"{stem}.mp4"

    config = RenderJobConfig(
        job_id=stem,
        script_text=narration_text,
        work_dir=work_dir / stem,
        output_path=out_path,
        caption_style=CaptionStyleConfig(
            font_name="Impact",
            position="bottom",
            max_words_per_line=4,
        ),
        resolution=VideoResolution(width=1080, height=1920),
    )

    return engine.process_render_job(config, on_progress=print_progress)


def main():
    parser = argparse.ArgumentParser(description="Run a batch of scripts through ShortsPipeline")
    parser.add_argument("--scripts-dir", type=Path, required=True)
    parser.add_argument("--out-dir", type=Path, default=Path("final"))
    parser.add_argument("--work-dir", type=Path, default=Path("_work"))
    args = parser.parse_args()

    scripts = sorted(args.scripts_dir.glob("*.txt"))
    if not scripts:
        print(f"No .txt scripts found in {args.scripts_dir}")
        return

    args.out_dir.mkdir(parents=True, exist_ok=True)
    engine = ShortsPipelineEngine()

    failures = []
    for script_path in scripts:
        print(f"\n--- Processing Script: {script_path.name} ---")
        try:
            process_one(engine, script_path, args.work_dir, args.out_dir)
        except Exception as e:
            print(f"[{script_path.stem}] FAILED: {e}")
            failures.append(script_path.stem)

    print(f"\n==========================================")
    print(f"Batch complete: {len(scripts) - len(failures)}/{len(scripts)} succeeded.")
    if failures:
        print(f"Failed scripts: {', '.join(failures)}")


if __name__ == "__main__":
    main()

"""
Batch orchestrator: turns a folder of script .txt files into finished,
captioned vertical videos.

Antigravity writes the scripts (creative work, belongs in the cloud).
This script does the deterministic part -- voice, footage, assembly,
captions -- all locally, tuned for a 4GB GPU + 16GB RAM machine.

Usage:
    python run_batch.py --scripts-dir scripts --out-dir final

Script format: plain narration text. Background B-roll is selected at random
from the clips/segments folder.
"""
import argparse
from pathlib import Path

from pipeline.voice import script_to_audio
from pipeline.footage import select_random_clip
from pipeline.captions import audio_to_ass
from pipeline.assemble import assemble


def process_one(script_path: Path, work_dir: Path, out_dir: Path) -> Path:
    stem = script_path.stem
    narration_text = script_path.read_text(encoding="utf-8").strip()

    audio_path = work_dir / "audio" / f"{stem}.wav"
    footage_path = work_dir / "footage" / f"{stem}.mp4"
    ass_path = work_dir / "captions" / f"{stem}.ass"
    out_path = out_dir / f"{stem}.mp4"

    print(f"[{stem}] generating voice...")
    script_to_audio(narration_text, audio_path)

    print(f"[{stem}] selecting random background footage...")
    select_random_clip(footage_path)

    print(f"[{stem}] generating captions...")
    audio_to_ass(audio_path, ass_path)

    print(f"[{stem}] assembling final video...")
    assemble(footage_path, audio_path, ass_path, out_path)

    print(f"[{stem}] done -> {out_path}")
    return out_path


def main():
    parser = argparse.ArgumentParser(description="Run a batch of scripts through the full pipeline")
    parser.add_argument("--scripts-dir", type=Path, required=True)
    parser.add_argument("--out-dir", type=Path, default=Path("final"))
    parser.add_argument("--work-dir", type=Path, default=Path("_work"))
    args = parser.parse_args()

    scripts = sorted(args.scripts_dir.glob("*.txt"))
    if not scripts:
        print(f"No .txt scripts found in {args.scripts_dir}")
        return

    args.out_dir.mkdir(parents=True, exist_ok=True)
    failures = []
    for script_path in scripts:
        try:
            process_one(script_path, args.work_dir, args.out_dir)
        except Exception as e:
            print(f"[{script_path.stem}] FAILED: {e}")
            failures.append(script_path.stem)

    print(f"\nBatch complete: {len(scripts) - len(failures)}/{len(scripts)} succeeded.")
    if failures:
        print(f"Failed: {', '.join(failures)}")


if __name__ == "__main__":
    main()

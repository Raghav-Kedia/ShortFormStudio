"""
Select a random local clip from the clips/segments folder to use as
B-roll behind the narration. No network requests or API keys involved.
"""
import argparse
import random
import shutil
from pathlib import Path


def select_random_clip(out_path: Path) -> Path:
    """Select a random mp4 clip from clips/segments and copy it to out_path."""
    segments_dir = Path(__file__).resolve().parent.parent / "clips" / "segments"
    if not segments_dir.exists():
        raise FileNotFoundError(f"Segments directory not found at: {segments_dir}")

    video_files = list(segments_dir.glob("*.mp4"))
    if not video_files:
        raise FileNotFoundError(f"No .mp4 video files found in: {segments_dir}")

    selected_clip = random.choice(video_files)

    out_path.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(selected_clip, out_path)
    return out_path


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Select a random stock clip")
    parser.add_argument("out_file", type=Path)
    args = parser.parse_args()

    path = select_random_clip(args.out_file)
    print(f"Selected random clip: {path}")

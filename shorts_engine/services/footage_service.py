"""
Footage & B-Roll Management Service.
Selects clips from local library or custom user clip folders.
"""
import random
import shutil
from pathlib import Path
from typing import Optional, List

from shorts_engine.config import settings


class FootageService:
    def __init__(self, default_segments_dir: Optional[Path] = None):
        self.default_segments_dir = (
            Path(default_segments_dir) if default_segments_dir else settings.default_segments_dir
        )

    def get_available_clips(self, segments_dir: Optional[Path] = None) -> List[Path]:
        target_dir = Path(segments_dir) if segments_dir else self.default_segments_dir
        if not target_dir.exists():
            raise FileNotFoundError(f"Segments directory not found at: {target_dir}")

        clips = sorted(list(target_dir.glob("*.mp4")))
        if not clips:
            raise FileNotFoundError(f"No .mp4 clips found in: {target_dir}")
        return clips

    def select_clip(
        self,
        out_path: Path,
        segments_dir: Optional[Path] = None,
        clip_name: Optional[str] = None
    ) -> Path:
        """Select a clip (randomly or by name) and copy to out_path."""
        clips = self.get_available_clips(segments_dir)

        if clip_name:
            matching = [c for c in clips if c.name == clip_name or c.stem == clip_name]
            if not matching:
                raise FileNotFoundError(f"Clip '{clip_name}' not found in segments directory.")
            selected_clip = matching[0]
        else:
            selected_clip = random.choice(clips)

        out_path.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(selected_clip, out_path)
        return out_path


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description="Select a background clip using FootageService")
    parser.add_argument("out_file", type=Path)
    args = parser.parse_args()

    service = FootageService()
    path = service.select_clip(args.out_file)
    print(f"Selected clip -> {path}")


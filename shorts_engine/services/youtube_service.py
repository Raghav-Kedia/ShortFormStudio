"""
YouTube Download & Metadata Service using yt-dlp.
Supports audio-only downloading for transcription and video downloading for clipping.
Enforces max 2-hour duration limit.
"""
import re
import uuid
from pathlib import Path
from typing import Optional, Dict, Any, Callable
import yt_dlp

from shorts_engine.config import settings

YOUTUBE_URL_REGEX = re.compile(
    r"^(https?://)?(www\.)?(youtube\.com/(watch\?v=|shorts/|live/|embed/)|youtu\.be/)[A-Za-z0-9_-]{11}.*$"
)

MAX_YOUTUBE_DURATION_SECONDS = 7200  # 2 Hours


class YouTubeService:
    @staticmethod
    def validate_url(url: str) -> bool:
        """Check if string matches standard YouTube URL pattern."""
        if not url:
            return False
        return bool(YOUTUBE_URL_REGEX.match(url.strip()))

    @staticmethod
    def get_video_info(url: str) -> Dict[str, Any]:
        """
        Fetch video metadata without downloading.
        Raises ValueError if video exceeds 2-hour limit or is invalid/unavailable.
        """
        url = url.strip()
        if not YouTubeService.validate_url(url):
            raise ValueError(f"Invalid YouTube URL: '{url}'")

        ydl_opts = {
            "quiet": True,
            "no_warnings": True,
            "skip_download": True,
            "format": "best",
        }

        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            try:
                info = ydl.extract_info(url, download=False)
            except Exception as e:
                raise ValueError(f"Failed to fetch YouTube info: {e}") from e

        duration = info.get("duration", 0) or 0
        if duration > MAX_YOUTUBE_DURATION_SECONDS:
            hours = duration / 3600
            raise ValueError(
                f"Video duration ({hours:.1f} hours) exceeds maximum allowed limit of 2 hours."
            )

        # Select high quality thumbnail
        thumbnails = info.get("thumbnails", [])
        thumbnail_url = info.get("thumbnail", "")
        if thumbnails:
            thumbnail_url = thumbnails[-1].get("url", thumbnail_url)

        return {
            "id": info.get("id"),
            "title": info.get("title", "Untitled YouTube Video"),
            "duration": duration,
            "duration_formatted": f"{int(duration // 60)}m {int(duration % 60)}s",
            "thumbnail": thumbnail_url,
            "channel": info.get("uploader") or info.get("channel") or "Unknown Channel",
            "url": url,
        }

    def download_audio(
        self,
        url: str,
        output_dir: Optional[Path] = None,
        progress_cb: Optional[Callable[[float, str], None]] = None,
    ) -> Path:
        """
        Download YouTube audio track to disk.
        Returns Path to downloaded audio file (e.g. .m4a or .mp3).
        """
        info = self.get_video_info(url)
        out_dir = output_dir or settings.uploads_dir
        out_dir.mkdir(parents=True, exist_ok=True)

        safe_id = info["id"] or uuid.uuid4().hex[:6]
        out_filename = f"yt_audio_{safe_id}_{uuid.uuid4().hex[:4]}.m4a"
        out_path = out_dir / out_filename

        def _ydl_hook(d: dict):
            if progress_cb and d.get("status") == "downloading":
                total = d.get("total_bytes") or d.get("total_bytes_estimate") or 0
                downloaded = d.get("downloaded_bytes") or 0
                if total > 0:
                    pct = round((downloaded / total) * 100, 1)
                    progress_cb(pct, f"Downloading YouTube audio: {pct}%")

        ydl_opts = {
            "format": "bestaudio[ext=m4a]/bestaudio/best",
            "outtmpl": str(out_path),
            "quiet": True,
            "no_warnings": True,
            "progress_hooks": [_ydl_hook],
            "postprocessors": [{
                "key": "FFmpegExtractAudio",
                "preferredcodec": "m4a",
            }],
        }

        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            ydl.download([url])

        # Verify output path or locate resulting file
        if not out_path.exists():
            # Check if extension changed (e.g. .mp3/.opus)
            matches = list(out_dir.glob(f"yt_audio_{safe_id}*"))
            if matches:
                return matches[0]
            raise FileNotFoundError(f"Downloaded YouTube audio file missing at {out_path}")

        return out_path

    def download_video(
        self,
        url: str,
        output_dir: Optional[Path] = None,
        max_height: int = 1080,
        progress_cb: Optional[Callable[[float, str], None]] = None,
    ) -> Path:
        """
        Download YouTube video track (up to max_height, e.g. 1080p) to disk.
        Returns Path to downloaded MP4 video file.
        """
        info = self.get_video_info(url)
        out_dir = output_dir or settings.uploads_dir
        out_dir.mkdir(parents=True, exist_ok=True)

        safe_id = info["id"] or uuid.uuid4().hex[:6]
        out_filename = f"yt_video_{safe_id}_{uuid.uuid4().hex[:4]}.mp4"
        out_path = out_dir / out_filename

        def _ydl_hook(d: dict):
            if progress_cb and d.get("status") == "downloading":
                total = d.get("total_bytes") or d.get("total_bytes_estimate") or 0
                downloaded = d.get("downloaded_bytes") or 0
                if total > 0:
                    pct = round((downloaded / total) * 100, 1)
                    progress_cb(pct, f"Downloading YouTube video: {pct}%")

        ydl_opts = {
            "format": f"bestvideo[height<={max_height}][ext=mp4]+bestaudio[ext=m4a]/best[height<={max_height}][ext=mp4]/best",
            "outtmpl": str(out_path),
            "quiet": True,
            "no_warnings": True,
            "merge_output_format": "mp4",
            "progress_hooks": [_ydl_hook],
        }

        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            ydl.download([url])

        if not out_path.exists():
            matches = list(out_dir.glob(f"yt_video_{safe_id}*"))
            if matches:
                return matches[0]
            raise FileNotFoundError(f"Downloaded YouTube video file missing at {out_path}")

        return out_path

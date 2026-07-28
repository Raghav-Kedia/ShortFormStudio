"""
Auto Content Clipping Service using faster-whisper, Gemini LLM scoring, OpenCV smart reframing, and ASS captioning.
"""
import os
import json
import re
import subprocess
from pathlib import Path
from typing import List, Dict, Any, Optional, Callable
import cv2
from google import genai
from google.genai import types
from pydantic import BaseModel, Field

from shorts_engine.config import settings
from shorts_engine.models import (
    ClipJobConfig,
    ClipCandidate,
    CaptionStyleConfig,
    JobStage,
    JobProgressEvent,
)
from shorts_engine.services.caption_service import CaptionService
from shorts_engine.services.assembly_service import AssemblyService
from shorts_engine.services.youtube_service import YouTubeService


class GeminiScoredClip(BaseModel):
    id: int
    score: int = Field(..., ge=1, le=10, description="Virality score 1 to 10")
    title: str = Field(..., description="Short descriptive title for clip filename")
    reason: str = Field(..., description="Short explanation for score")


class GeminiScoringResponse(BaseModel):
    clips: List[GeminiScoredClip]


def sanitize_filename(name: str) -> str:
    """Sanitize title string for safe filesystem usage."""
    s = re.sub(r"[^\w\s-]", "", name).strip().lower()
    return re.sub(r"[-\s]+", "_", s)[:40]


class ClipService:
    def __init__(
        self,
        caption_service: Optional[CaptionService] = None,
        assembly_service: Optional[AssemblyService] = None,
        gemini_api_key: Optional[str] = None,
    ):
        self.caption_service = caption_service or CaptionService()
        self.assembly_service = assembly_service or AssemblyService()
        self.genai_client = None
        self._cached_api_key = None

        if gemini_api_key:
            self.genai_client = genai.Client(api_key=gemini_api_key)
            self._cached_api_key = gemini_api_key

    def _get_genai_client(self) -> genai.Client:
        current_key = os.environ.get("GEMINI_API_KEY", "").strip()
        
        # If initialized with a custom explicit key or cached matching key, use it
        if self.genai_client and self._cached_api_key == current_key and current_key:
            return self.genai_client

        if not current_key:
            raise ValueError(
                "GEMINI_API_KEY is not set. Please set it in your Settings dashboard or .env file."
            )

        self.genai_client = genai.Client(api_key=current_key)
        self._cached_api_key = current_key
        return self.genai_client

    def _transcribe_full(self, video_path: Path, work_dir: Path) -> List[Dict[str, Any]]:
        """Transcribe full source video and extract word timestamps."""
        transcript_file = work_dir / "full_transcript.json"
        if transcript_file.exists():
            try:
                data = json.loads(transcript_file.read_text(encoding="utf-8"))
                if isinstance(data, list) and data:
                    return data
            except Exception:
                pass

        model = self.caption_service._get_model()
        segments, _ = model.transcribe(
            str(video_path),
            word_timestamps=True,
            beam_size=1,
            vad_filter=True,
        )

        words = []
        for seg in segments:
            if hasattr(seg, "words") and seg.words:
                for w in seg.words:
                    cleaned_word = w.word.strip()
                    if cleaned_word:
                        words.append({
                            "start": float(w.start),
                            "end": float(w.end),
                            "word": cleaned_word,
                        })
            else:
                for w in seg.text.strip().split():
                    words.append({
                        "start": float(seg.start),
                        "end": float(seg.end),
                        "word": w,
                    })

        work_dir.mkdir(parents=True, exist_ok=True)
        transcript_file.write_text(json.dumps(words, indent=2), encoding="utf-8")
        return words

    def _score_segments(
        self,
        words: List[Dict[str, Any]],
        min_dur: float,
        max_dur: float,
        score_threshold: int,
        top_n: Optional[int],
        gemini_model: str,
        work_dir: Optional[Path] = None,
    ) -> List[ClipCandidate]:
        """Group transcript into candidate windows and score them via Gemini LLM (with caching)."""
        if not words:
            return []

        scores_file = work_dir / "scored_clips.json" if work_dir else None
        all_candidates: List[ClipCandidate] = []

        if scores_file and scores_file.exists():
            try:
                cached_data = json.loads(scores_file.read_text(encoding="utf-8"))
                if isinstance(cached_data, list) and cached_data:
                    for item in cached_data:
                        all_candidates.append(ClipCandidate(**item))
            except Exception:
                all_candidates = []

        if not all_candidates:
            total_duration = words[-1]["end"]
            if total_duration < min_dur:
                return []

            # Create candidate windows with 50% overlap
            step_size = max(10.0, min_dur / 2.0)
            windows = []
            win_id = 1

            curr_start = 0.0
            while curr_start + min_dur <= total_duration:
                curr_end = min(curr_start + max_dur, total_duration)
                
                # Extract words in range
                window_words = [
                    w for w in words
                    if w["start"] >= curr_start and w["end"] <= curr_end
                ]

                if window_words:
                    actual_start = window_words[0]["start"]
                    actual_end = window_words[-1]["end"]
                    dur = actual_end - actual_start

                    if min_dur <= dur <= max_dur + 5.0:
                        text_str = " ".join(w["word"] for w in window_words)
                        windows.append({
                            "id": win_id,
                            "start": round(actual_start, 2),
                            "end": round(actual_end, 2),
                            "duration": round(dur, 2),
                            "text": text_str,
                        })
                        win_id += 1

                curr_start += step_size

            if not windows:
                return []

            # Batch scoring prompt to Gemini
            client = self._get_genai_client()
            
            prompt = f"""You are an expert viral content editor for TikTok, YouTube Shorts, and Instagram Reels.
Analyze the following transcript segments from a video and evaluate each segment's potential to become a standalone short-form viral clip.

Evaluation criteria:
1. Has a strong 3-second hook or compelling opening sentence.
2. Represents a complete, self-contained thought, story, advice, or interesting discussion point.
3. High emotional value, curiosity, humor, or educational insight.
4. Score from 1 to 10 (where 10 = viral potential, 1 = mid-sentence filler or boring).

Candidate segments:
{json.dumps(windows, indent=2)}

Return your evaluations strictly matching the JSON schema provided.
"""

            try:
                response = client.models.generate_content(
                    model=gemini_model,
                    contents=prompt,
                    config=types.GenerateContentConfig(
                        response_mime_type="application/json",
                        response_schema=GeminiScoringResponse,
                        temperature=0.2,
                    ),
                )
                parsed: GeminiScoringResponse = response.parsed
            except Exception as e:
                raise RuntimeError(f"Gemini API clip scoring failed: {e}") from e

            # Map back results to candidate clips
            window_map = {w["id"]: w for w in windows}

            if parsed and parsed.clips:
                for item in parsed.clips:
                    if item.id in window_map:
                        w = window_map[item.id]
                        all_candidates.append(
                            ClipCandidate(
                                start=w["start"],
                                end=w["end"],
                                score=item.score,
                                title=item.title,
                                reason=item.reason,
                            )
                        )

            # Cache scored candidates to file
            if scores_file and all_candidates:
                scores_file.parent.mkdir(parents=True, exist_ok=True)
                dumpable = [c.model_dump() for c in all_candidates]
                scores_file.write_text(json.dumps(dumpable, indent=2), encoding="utf-8")

        # Filter candidates by score_threshold
        filtered = [c for c in all_candidates if c.score >= score_threshold]

        # Sort candidates by score descending
        filtered.sort(key=lambda c: c.score, reverse=True)

        # Apply top_n cap if specified
        if top_n is not None and top_n > 0:
            filtered = filtered[:top_n]

        # Sort selected clips sequentially by start time
        filtered.sort(key=lambda c: c.start)
        return filtered

    def _reframe_clip(
        self,
        raw_clip_path: Path,
        out_path: Path,
        out_w: int = 1080,
        out_h: int = 1920,
        strategy: str = "fit_blur",
    ) -> Path:
        """Smart reframe landscape 16:9 video to 9:16 vertical format."""
        out_path.parent.mkdir(parents=True, exist_ok=True)
        info = self.assembly_service.get_video_info(raw_clip_path)
        src_w = info.get("width", 1920)
        src_h = info.get("height", 1080)

        use_nvenc = self.assembly_service.nvenc_available()
        encoder = ["-c:v", "h264_nvenc", "-preset", "p1", "-rc", "vbr", "-cq", "23"] \
            if use_nvenc else \
            ["-c:v", "libx264", "-preset", "veryfast", "-crf", "23"]

        if strategy == "fit_blur":
            # Scale video to fit width, overlay on top of blurred background filling 9:16 frame
            filter_args = [
                "-filter_complex",
                f"[0:v]scale={out_w}:{out_h}:force_original_aspect_ratio=increase,"
                f"crop={out_w}:{out_h},boxblur=luma_radius=25:luma_power=2[bg];"
                f"[0:v]scale={out_w}:-1[fg];"
                f"[bg][fg]overlay=0:(H-h)/2"
            ]
        elif strategy == "fit":
            # Scale video to fit width with solid black bars top and bottom
            filter_args = [
                "-vf", f"scale={out_w}:-1,pad={out_w}:{out_h}:0:(oh-ih)/2:black"
            ]
        else:
            # Crop strategies: 'face' (face detection median crop) or 'center' (static center crop)
            crop_w = int(src_h * (out_w / out_h))
            if crop_w > src_w:
                crop_w = src_w

            crop_x = int((src_w - crop_w) / 2)  # Default center crop

            if strategy == "face" and crop_w < src_w:
                face_centers = []
                try:
                    cap = cv2.VideoCapture(str(raw_clip_path))
                    fps = cap.get(cv2.CAP_PROP_FPS) or 30.0
                    step_frames = int(fps)  # Sample ~1 frame per second

                    cascade_path = cv2.data.haarcascades + "haarcascade_frontalface_default.xml"
                    face_cascade = cv2.CascadeClassifier(cascade_path)

                    frame_idx = 0
                    while cap.isOpened():
                        ret, frame = cap.read()
                        if not ret:
                            break

                        if frame_idx % step_frames == 0:
                            gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
                            faces = face_cascade.detectMultiScale(
                                gray, scaleFactor=1.1, minNeighbors=5, minSize=(60, 60)
                            )
                            for (x, y, w, h) in faces:
                                face_centers.append(x + w / 2.0)

                        frame_idx += 1

                    cap.release()
                except Exception:
                    face_centers = []

                if face_centers:
                    # Find median face center X
                    face_centers.sort()
                    median_x = face_centers[len(face_centers) // 2]
                    crop_x = int(median_x - crop_w / 2.0)
                    # Clamp crop_x to video frame bounds
                    crop_x = max(0, min(src_w - crop_w, crop_x))

            filter_args = [
                "-vf", f"crop={crop_w}:{src_h}:{crop_x}:0,scale={out_w}:{out_h}:flags=fast_bilinear"
            ]

        cmd = [
            "ffmpeg", "-y",
            "-threads", "0",
            "-i", str(raw_clip_path),
            *filter_args,
            "-c:a", "copy",
            *encoder,
            str(out_path),
        ]

        try:
            subprocess.run(cmd, check=True)
        except subprocess.CalledProcessError:
            cpu_cmd = [
                "ffmpeg", "-y",
                "-threads", "0",
                "-i", str(raw_clip_path),
                *filter_args,
                "-c:a", "aac", "-b:a", "192k",
                "-c:v", "libx264", "-preset", "veryfast", "-crf", "23",
                str(out_path),
            ]
            subprocess.run(cpu_cmd, check=True)

        return out_path


    def extract_clips(
        self,
        config: ClipJobConfig,
        on_progress: Optional[Callable[[JobProgressEvent], None]] = None,
    ) -> List[Path]:
        """Extract, reframe, and auto-caption shorts from a long-form input video."""
        job_id = config.job_id
        work_dir = config.work_dir or (settings.default_work_dir / job_id)
        config.output_dir.mkdir(parents=True, exist_ok=True)

        def _notify(stage: JobStage, progress: float, message: str, error: Optional[str] = None):
            if on_progress:
                event = JobProgressEvent(
                    job_id=job_id,
                    stage=stage,
                    progress=progress,
                    message=message,
                    error=error,
                )
                on_progress(event)

        is_downloaded_yt = False
        try:
            # 0. Download YouTube video if requested
            if config.youtube_url:
                _notify(JobStage.DOWNLOADING_YOUTUBE, 5.0, f"Downloading YouTube video: {config.youtube_url}")
                yt_service = YouTubeService()

                def _yt_cb(pct: float, msg: str):
                    _notify(JobStage.DOWNLOADING_YOUTUBE, 5.0 + (pct * 0.15), msg)

                config.video_path = yt_service.download_video(
                    url=config.youtube_url,
                    output_dir=settings.uploads_dir,
                    progress_cb=_yt_cb,
                )
                is_downloaded_yt = True

            # 1. Probe source video
            if not config.video_path or not config.video_path.exists():
                raise FileNotFoundError(f"Input video file not found: {config.video_path}")
            _notify(JobStage.PENDING, 20.0, f"Probing source video: {config.video_path.name}")

            # 2. Transcribe source video
            _notify(JobStage.TRANSCRIBING_CAPTIONS, 15.0, "Transcribing full video audio stream...")
            words = self._transcribe_full(config.video_path, work_dir)

            # 3. Analyze transcript with Gemini LLM (with caching)
            scores_file = work_dir / "scored_clips.json"
            if scores_file.exists():
                _notify(JobStage.ANALYZING_TRANSCRIPT, 40.0, "Loading cached clip scores from work_dir...")
            else:
                _notify(JobStage.ANALYZING_TRANSCRIPT, 40.0, "Scoring viral candidate clips with Gemini API...")

            candidates = self._score_segments(
                words=words,
                min_dur=config.min_duration,
                max_dur=config.max_duration,
                score_threshold=config.score_threshold,
                top_n=config.top_n,
                gemini_model=config.gemini_model,
                work_dir=work_dir,
            )


            if not candidates:
                _notify(
                    JobStage.COMPLETED,
                    100.0,
                    f"No clips met score threshold >= {config.score_threshold}.",
                )
                return []

            _notify(
                JobStage.EXTRACTING_CLIPS,
                50.0,
                f"Selected {len(candidates)} high-scoring clip(s) to render.",
            )

            rendered_files: List[Path] = []
            total_clips = len(candidates)

            # 4. Render each clip
            for idx, clip in enumerate(candidates, start=1):
                clip_pct = 50.0 + (idx / total_clips) * 45.0
                safe_title = sanitize_filename(clip.title) or f"clip_{idx:02d}"
                file_stem = f"{job_id}_clip_{idx:02d}_{safe_title}"

                clip_work_dir = work_dir / f"clip_{idx:02d}"
                raw_clip_path = clip_work_dir / "raw_trimmed.mp4"
                reframed_clip_path = clip_work_dir / "reframed_916.mp4"
                ass_path = clip_work_dir / "captions.ass"
                final_out_path = config.output_dir / f"{file_stem}.mp4"

                _notify(
                    JobStage.EXTRACTING_CLIPS,
                    clip_pct - 3.0,
                    f"[{idx}/{total_clips}] Trimming segment ({clip.start:.1f}s - {clip.end:.1f}s, score {clip.score}/10)",
                )

                # Step 4a: Fast stream-copy trim
                clip_work_dir.mkdir(parents=True, exist_ok=True)
                trim_cmd = [
                    "ffmpeg", "-y",
                    "-ss", str(clip.start),
                    "-to", str(clip.end),
                    "-i", str(config.video_path),
                    "-c", "copy",
                    str(raw_clip_path),
                ]
                subprocess.run(trim_cmd, check=True)

                # Step 4b: Smart reframe to 9:16
                _notify(
                    JobStage.REFRAMING_VIDEO,
                    clip_pct - 2.0,
                    f"[{idx}/{total_clips}] Smart reframing 16:9 -> 9:16 ({config.reframe_strategy} mode)...",
                )
                self._reframe_clip(
                    raw_clip_path=raw_clip_path,
                    out_path=reframed_clip_path,
                    out_w=config.resolution.width,
                    out_h=config.resolution.height,
                    strategy=config.reframe_strategy,
                )

                # Step 4c: Auto-caption reframed clip
                _notify(
                    JobStage.TRANSCRIBING_CAPTIONS,
                    clip_pct - 1.0,
                    f"[{idx}/{total_clips}] Generating animated ASS captions...",
                )
                self.caption_service.generate_ass(
                    audio_path=reframed_clip_path,
                    out_ass=ass_path,
                    style=config.caption_style,
                    play_res_x=config.resolution.width,
                    play_res_y=config.resolution.height,
                )

                # Step 4d: Burn captions into final clip
                _notify(
                    JobStage.ASSEMBLING_VIDEO,
                    clip_pct,
                    f"[{idx}/{total_clips}] Burning captions into final short...",
                )
                self.assembly_service.caption_video(
                    input_path=reframed_clip_path,
                    ass_path=ass_path,
                    out_path=final_out_path,
                )

                rendered_files.append(final_out_path)

            _notify(
                JobStage.COMPLETED,
                100.0,
                f"Successfully extracted {len(rendered_files)} clip(s) to {config.output_dir}",
            )
            return rendered_files

        except Exception as e:
            _notify(JobStage.FAILED, 0.0, f"Clip extraction failed: {e}", error=str(e))
            raise e
        finally:
            if not getattr(config, "keep_work_dir", False) and work_dir.exists():
                import shutil
                shutil.rmtree(work_dir, ignore_errors=True)
            if config.video_path and settings.uploads_dir in config.video_path.parents and config.video_path.exists():
                try:
                    config.video_path.unlink()
                except Exception:
                    pass

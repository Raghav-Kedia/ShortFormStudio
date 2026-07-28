"""
Caption & Subtitle Generation Service using faster-whisper.
Generates word-level animated ASS subtitles.
"""
import os
from pathlib import Path
from typing import Optional
from faster_whisper import WhisperModel

from shorts_engine.config import settings
from shorts_engine.models import CaptionStyleConfig


class CaptionService:
    # Class-level model cache keyed by (model_size, device, compute_type, cpu_threads)
    _model_cache: dict = {}

    def __init__(
        self,
        model_size: str = settings.whisper_model_size,
        device: str = settings.whisper_default_device,
        compute_type: Optional[str] = None,
        cpu_threads: int = 0,
    ):
        self.model_size = model_size
        self.device = device
        self.compute_type = compute_type or ("int8" if device == "cpu" else "int8_float16")
        self.cpu_threads = cpu_threads

    def _get_model(self) -> WhisperModel:
        cache_key = (self.model_size, self.device, self.compute_type, self.cpu_threads)
        if cache_key not in self._model_cache:
            kwargs = {}
            if self.cpu_threads > 0:
                kwargs["cpu_threads"] = self.cpu_threads
            self._model_cache[cache_key] = WhisperModel(
                self.model_size,
                device=self.device,
                compute_type=self.compute_type,
                **kwargs
            )
        return self._model_cache[cache_key]

    def pre_warm(self) -> None:
        """Pre-load Whisper model into memory ahead of time."""
        self._get_model()

    def generate_ass(
        self,
        audio_path: Path | str,
        out_ass: Path | str,
        style: Optional[CaptionStyleConfig] = None,
        play_res_x: int = 1080,
        play_res_y: int = 1920,
    ) -> Path:
        """Transcribe audio and render ASS animated subtitle file."""
        audio_path = Path(audio_path)
        out_ass = Path(out_ass)
        if style is None:
            style = CaptionStyleConfig()

        font_size = style.font_size
        if font_size is None:
            font_size = max(24, int(min(play_res_x, play_res_y) * 0.08))

        model = self._get_model()
        segments, _ = model.transcribe(
            str(audio_path),
            word_timestamps=True,
            beam_size=1,
            vad_filter=True,
        )


        def fmt_ass(t: float) -> str:
            h, rem = divmod(t, 3600)
            m, s = divmod(rem, 60)
            cs = int(round((s - int(s)) * 100))
            if cs >= 100:
                s += 1
                cs = 0
            return f"{int(h):d}:{int(m):02d}:{int(s):02d}.{cs:02d}"

        words = []
        for seg in segments:
            if hasattr(seg, "words") and seg.words:
                for w in seg.words:
                    cleaned_word = w.word.strip()
                    if cleaned_word:
                        words.append({
                            "start": w.start,
                            "end": w.end,
                            "word": cleaned_word,
                        })
            else:
                for w in seg.text.strip().split():
                    words.append({
                        "start": seg.start,
                        "end": seg.end,
                        "word": w,
                    })

        if not words:
            out_ass.parent.mkdir(parents=True, exist_ok=True)
            out_ass.write_text("", encoding="utf-8")
            return out_ass

        chunks = []
        current_chunk = []
        for idx, w in enumerate(words):
            current_chunk.append(w)
            is_last_word = (idx == len(words) - 1)
            ends_with_sentence_punct = any(w["word"].endswith(p) for p in (".", "!", "?"))
            reached_max_words = (len(current_chunk) >= style.max_words_per_line)

            has_large_gap = False
            if idx < len(words) - 1:
                next_start = words[idx + 1]["start"]
                if next_start - w["end"] > 0.8:
                    has_large_gap = True

            if is_last_word or ends_with_sentence_punct or reached_max_words or has_large_gap:
                chunks.append(current_chunk)
                current_chunk = []

        pos_lower = str(style.position).lower()
        margin_v = style.margin_v

        # Determine vertical percentage (0% = top, 100% = bottom)
        vert_pct = getattr(style, "vertical_pct", 78.0)
        if pos_lower in ("top", "8"):
            vert_pct = 15.0
        elif pos_lower in ("middle", "center", "5"):
            vert_pct = 50.0

        if margin_v is None:
            if vert_pct <= 35.0:
                alignment = 8  # Top-center alignment (margin measured from top)
                margin_v = max(0, int((vert_pct / 100.0) * play_res_y))
            else:
                alignment = 2  # Bottom-center alignment (margin measured from bottom)
                margin_v = max(0, int((1.0 - (vert_pct / 100.0)) * play_res_y))
        else:
            alignment = 8 if vert_pct <= 35.0 else 2

        header = f"""[Script Info]
ScriptType: v4.00+
PlayResX: {play_res_x}
PlayResY: {play_res_y}
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Default,{style.font_name},{font_size},&H00FFFFFF&,{style.highlight_color_ass},&H00000000&,&H80000000&,1,0,0,0,100,100,0,0,1,5,2,{alignment},40,40,{margin_v},1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""

        dialogue_lines = []
        for chunk in chunks:
            for active_idx, target_word in enumerate(chunk):
                start_time = target_word["start"]

                if active_idx < len(chunk) - 1:
                    next_word_start = chunk[active_idx + 1]["start"]
                    end_time = max(next_word_start, start_time + 0.05)
                else:
                    end_time = max(target_word["end"], start_time + 0.05)

                formatted_words = []
                for idx, w in enumerate(chunk):
                    if idx == active_idx:
                        formatted_words.append(
                            f'{{\\fscx100\\fscy100\\t(0,{style.anim_ms},\\fscy{style.vertical_scale})\\c{style.highlight_color_ass}}}{w["word"]}{{\\r}}'
                        )
                    else:
                        formatted_words.append(f'{{\\fscx100\\fscy100\\c&H00FFFFFF&}}{w["word"]}{{\\r}}')

                fade_tag = r"{\fad(80,0)}" if active_idx == 0 else ""
                chunk_text = fade_tag + " ".join(formatted_words)
                line = f"Dialogue: 0,{fmt_ass(start_time)},{fmt_ass(end_time)},Default,,0,0,0,,{chunk_text}"
                dialogue_lines.append(line)

        out_ass.parent.mkdir(parents=True, exist_ok=True)
        out_ass.write_text(header + "\n".join(dialogue_lines), encoding="utf-8")
        return out_ass

    def transcribe_full_text(
        self,
        audio_or_video_path: Path | str,
        language: Optional[str] = None,
        task: str = "transcribe",
    ) -> dict:
        """Transcribe full media file and return structured text, SRT, VTT, and word timestamps."""
        path = Path(audio_or_video_path)
        if not path.exists():
            raise FileNotFoundError(f"Media file not found: {path}")

        model = self._get_model()
        transcribe_kwargs = {
            "word_timestamps": True,
            "beam_size": 1,
            "vad_filter": True,
            "task": task,
        }
        if language and language != "auto":
            transcribe_kwargs["language"] = language

        segments_iter, info = model.transcribe(str(path), **transcribe_kwargs)

        def fmt_timestamp_srt(t: float) -> str:
            h, rem = divmod(t, 3600)
            m, s = divmod(rem, 60)
            ms = int(round((s - int(s)) * 1000))
            if ms >= 1000:
                s += 1
                ms = 0
            return f"{int(h):02d}:{int(m):02d}:{int(s):02d},{ms:03d}"

        def fmt_timestamp_vtt(t: float) -> str:
            h, rem = divmod(t, 3600)
            m, s = divmod(rem, 60)
            ms = int(round((s - int(s)) * 1000))
            if ms >= 1000:
                s += 1
                ms = 0
            return f"{int(h):02d}:{int(m):02d}:{int(s):02d}.{ms:03d}"

        formatted_segments = []
        full_text_list = []
        srt_lines = []
        vtt_lines = ["WEBVTT", ""]

        for idx, seg in enumerate(segments_iter, start=1):
            seg_text = seg.text.strip()
            full_text_list.append(seg_text)

            srt_lines.append(f"{idx}\n{fmt_timestamp_srt(seg.start)} --> {fmt_timestamp_srt(seg.end)}\n{seg_text}\n")
            vtt_lines.append(f"{fmt_timestamp_vtt(seg.start)} --> {fmt_timestamp_vtt(seg.end)}\n{seg_text}\n")

            words_data = []
            if hasattr(seg, "words") and seg.words:
                for w in seg.words:
                    words_data.append({
                        "word": w.word.strip(),
                        "start": round(float(w.start), 2),
                        "end": round(float(w.end), 2),
                    })

            formatted_segments.append({
                "id": idx,
                "start": round(float(seg.start), 2),
                "end": round(float(seg.end), 2),
                "text": seg_text,
                "words": words_data,
            })

        return {
            "detected_language": info.language if hasattr(info, "language") else (language or "en"),
            "language_probability": round(float(info.language_probability), 4) if hasattr(info, "language_probability") else 1.0,
            "duration": round(float(info.duration), 2) if hasattr(info, "duration") else 0.0,
            "text": "\n".join(full_text_list),
            "srt": "\n".join(srt_lines),
            "vtt": "\n".join(vtt_lines),
            "segments": formatted_segments,
        }


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description="Generate ASS captions from an audio file using CaptionService")
    parser.add_argument("audio_file", type=Path)
    parser.add_argument("out_ass", type=Path)
    parser.add_argument("--device", default="cpu", choices=["cpu", "cuda"])
    args = parser.parse_args()

    service = CaptionService(device=args.device)
    path = service.generate_ass(args.audio_file, args.out_ass)
    print(f"Wrote captions -> {path}")


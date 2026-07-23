"""
Auto-caption the voiceover with faster-whisper.

Defaults to CPU: a 30-60s clip transcribes in a few seconds on any modern
CPU, so GPU offload isn't worth the setup complexity on a 4GB card. If you
want it faster later, the "small" model only needs ~1GB VRAM and can share
the GPU fine with the NVENC encode step -- just switch device to "cuda".
"""
import argparse
from pathlib import Path

from faster_whisper import WhisperModel

_model = None


def _get_model(device: str = "cpu") -> WhisperModel:
    global _model
    if _model is None:
        compute_type = "int8" if device == "cpu" else "int8_float16"
        _model = WhisperModel("small", device=device, compute_type=compute_type)
    return _model


def audio_to_ass(
    audio_path: Path,
    out_ass: Path,
    device: str = "cpu",
    max_words_per_line: int = 4,
    font_name: str = "Impact",
    font_size: int = 110,
    highlight_color_ass: str = "&H0000D7FF&",  # Yellow in ASS BGR format (&H00BBGGRR&)
    vertical_scale: int = 110,
    anim_ms: int = 60,
    play_res_x: int = 1080,
    play_res_y: int = 1920,
    position: str = "bottom",
    margin_v: int | None = None,
) -> Path:
    model = _get_model(device)
    segments, _ = model.transcribe(str(audio_path), word_timestamps=True)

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
        reached_max_words = (len(current_chunk) >= max_words_per_line)

        has_large_gap = False
        if idx < len(words) - 1:
            next_start = words[idx + 1]["start"]
            if next_start - w["end"] > 0.8:
                has_large_gap = True

        if is_last_word or ends_with_sentence_punct or reached_max_words or has_large_gap:
            chunks.append(current_chunk)
            current_chunk = []

    pos_lower = position.lower()
    if pos_lower in ("top", "8"):
        alignment = 8
        if margin_v is None:
            margin_v = int(play_res_y * 0.15)
    elif pos_lower in ("middle", "center", "5"):
        alignment = 5
        if margin_v is None:
            margin_v = 0
    else:  # bottom, 2
        alignment = 2
        if margin_v is None:
            if play_res_y == 1920:
                margin_v = 840
            else:
                margin_v = int(play_res_y * 0.25)

    header = f"""[Script Info]
ScriptType: v4.00+
PlayResX: {play_res_x}
PlayResY: {play_res_y}
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Default,{font_name},{font_size},&H00FFFFFF&,&H0000D7FF&,&H00000000&,&H80000000&,1,0,0,0,100,100,0,0,1,5,2,{alignment},40,40,{margin_v},1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""

    dialogue_lines = []
    for chunk in chunks:
        for active_idx, target_word in enumerate(chunk):
            start_time = target_word["start"]

            # Bridge inter-word pauses within the same chunk so captions stay visible
            if active_idx < len(chunk) - 1:
                next_word_start = chunk[active_idx + 1]["start"]
                end_time = max(next_word_start, start_time + 0.05)
            else:
                end_time = max(target_word["end"], start_time + 0.05)

            formatted_words = []
            for idx, w in enumerate(chunk):
                if idx == active_idx:
                    # Vertical font scale animation (stretches taller vertically without changing horizontal width)
                    formatted_words.append(
                        f'{{\\fscx100\\fscy100\\t(0,{anim_ms},\\fscy{vertical_scale})\\c{highlight_color_ass}}}{w["word"]}{{\\r}}'
                    )
                else:
                    # Normal word at 100% scale in white
                    formatted_words.append(f'{{\\fscx100\\fscy100\\c&H00FFFFFF&}}{w["word"]}{{\\r}}')

            # Add fade-in on first word of chunk
            fade_tag = r"{\fad(80,0)}" if active_idx == 0 else ""
            chunk_text = fade_tag + " ".join(formatted_words)
            line = f"Dialogue: 0,{fmt_ass(start_time)},{fmt_ass(end_time)},Default,,0,0,0,,{chunk_text}"
            dialogue_lines.append(line)

    out_ass.parent.mkdir(parents=True, exist_ok=True)
    out_ass.write_text(header + "\n".join(dialogue_lines), encoding="utf-8")
    return out_ass


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Generate ASS captions from an audio file")
    parser.add_argument("audio_file", type=Path)
    parser.add_argument("out_ass", type=Path)
    parser.add_argument("--device", default="cpu", choices=["cpu", "cuda"])
    args = parser.parse_args()

    path = audio_to_ass(args.audio_file, args.out_ass, device=args.device)
    print(f"Wrote {path}")

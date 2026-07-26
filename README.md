# 🎬 ShortsPipeline

An automated, local-first **YouTube Shorts / TikTok / Reels video generation pipeline** written in Python.

`ShortsPipeline` turns plain text scripts into complete, professionally captioned, vertical (9:16) videos using state-of-the-art open-source AI models and FFmpeg hardware acceleration. It features a modern, object-oriented engine (`shorts_engine`) designed for high performance, typed Pydantic configurations, model pre-warming/singleton caching, and real-time progress callbacks—making it ready for local CLI batch processing or integration into web applications & REST APIs.

---

## 🌟 Key Features

* 🎙️ **Local TTS Voiceover Generation**: Uses `Kokoro-82M` (via `kokoro-onnx`) running on CPU for high-quality speech synthesis without consuming GPU memory.
* 📝 **Automated Word-Level Captions**: Utilizes `faster-whisper` (`small` int8 model with `beam_size=1` and `vad_filter=True`) to generate animated, styled `.ass` subtitles with word-by-word active highlighting and vertical bounce animation.
* ⚡ **High Performance & Model Pre-Warming**: Built-in singleton model caching and pre-warming (`VoiceService`, `CaptionService`), delivering up to **61% faster TTS** and **10x faster caption generation** across batch runs.
* 🎬 **Randomized B-Roll Selection**: Automatically pulls and loops background video segments from a local clip library (`clips/segments/` or custom user directories).
* ⚙️ **GPU Hardware-Accelerated Assembly**: Assembles video, voiceover, and burned-in captions using NVIDIA NVENC (`h264_nvenc`), with automatic fallback to CPU (`libx264`).
* 📦 **Batch Processing & Auto-Captioning CLI**: Converts entire folders of `.txt` script files into rendered `.mp4` videos in one command (`run_batch.py`) or auto-captions existing video files (`caption_video.py`).
* 🧠 **Built-in AI Scriptwriting Skill**: Includes an AI agent skill (`.agents/skills/script_writing/SKILL.md`) structured around viral retention psychology, 3-second hooks, body beat pacing, and CTAs.

---

## 🏗️ System Architecture & Workflow

```
               ┌────────────────────────┐
               │    Plain Text Script   │
               │   (scripts/*.txt)      │
               └───────────┬────────────┘
                           │
             ┌─────────────┴─────────────┐
             ▼                           ▼
  ┌────────────────────┐      ┌────────────────────┐
  │    VoiceService    │      │   FootageService   │
  │ (Kokoro TTS, CPU)  │      │(Clip Library Pick) │
  └──────────┬─────────┘      └──────────┬─────────┘
             │                           │
             ▼                           │
  ┌────────────────────┐                 │
  │   CaptionService   │                 │
  │ (faster-whisper)   │                 │
  └──────────┬─────────┘                 │
             │                           │
             └─────────────┬─────────────┘
                           ▼
              ┌────────────────────────┐
              │    AssemblyService     │
              │(FFmpeg + NVENC/libx264)│
              └────────────┬───────────┘
                           ▼
              ┌────────────────────────┐
              │   Final 9:16 Video     │
              │     (final/*.mp4)      │
              └────────────────────────┘
```

---

## 📁 Repository Structure

```
ShortsPipeline/
├── .agents/
│   └── skills/
│       └── script_writing/
│           └── SKILL.md            # Agent skill for writing high-retention viral scripts
├── shorts_engine/                  # Refactored Core Engine Package
│   ├── __init__.py                 # Core package exports
│   ├── config.py                   # Central Settings & Pydantic PipelineSettings
│   ├── models.py                   # Domain Data Models (Job, CaptionStyleConfig, Events)
│   ├── pipeline.py                 # ShortsPipelineEngine orchestrator with event callbacks
│   └── services/
│       ├── voice_service.py        # Object-Oriented Kokoro TTS Service (with caching & pre-warm)
│       ├── caption_service.py      # Object-Oriented Whisper & ASS Generator (optimised)
│       ├── footage_service.py      # B-Roll & Media Library Management Service
│       └── assembly_service.py     # FFmpeg Video Assembly & Hardware Encoder Engine
├── clips/
│   ├── fullClip.mp4                # Raw background video file
│   ├── split_video.py              # Tool to split long videos into segment clips
│   └── segments/                   # Library of cut background clips (.mp4)
├── scripts/                        # Input script text files (.txt)
├── final/                          # Destination folder for rendered output videos
├── captioned_videos/               # Destination folder for video auto-captioning outputs
├── _work/                          # Temporary working directory for intermediate files
├── run_batch.py                    # Main batch orchestrator entry point
├── caption_video.py                # Video auto-captioning CLI (single file & batch mode)
├── requirements.txt                # Python dependencies
├── kokoro-v1.0.onnx                # Kokoro ONNX model binary
└── voices-v1.0.bin                 # Kokoro voice embeddings binary
```

---

## 🛠️ Hardware Budget & Resource Strategy

This pipeline is engineered to run smoothly on constrained consumer hardware (e.g., GTX 1650 4GB VRAM):

| Component | Execution Unit | Memory / Resource Footprint | Rationale |
| :--- | :--- | :--- | :--- |
| **Voice (`VoiceService`)** | CPU | System RAM (~300MB) | Keeps VRAM free for encoding |
| **Captions (`CaptionService`)**| CPU (`int8`) | System RAM (~1GB) | Fast execution without VRAM lockup |
| **Assembly (`AssemblyService`)** | GPU NVENC | Dedicated NVENC HW Chip | NVENC operates independently of CUDA cores/VRAM |

---

## 🚀 Setup & Installation

### 1. Prerequisites
* **Python 3.10+** installed
* **FFmpeg** installed and accessible in system `PATH` (with NVIDIA NVENC support recommended).

### 2. Install Python Dependencies
```bash
python -m venv .venv
# Windows (PowerShell)
.venv\Scripts\Activate.ps1
# Linux/macOS
source .venv/bin/activate

pip install -r requirements.txt
```

### 3. Download Kokoro ONNX Model Files
Download the required Kokoro model and voice embedding files into the root directory:

```bash
# Model Weights (FP32 ~310MB or INT8 ~88MB)
curl -L -o kokoro-v1.0.onnx https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/kokoro-v1.0.onnx

# Voice Embeddings
curl -L -o voices-v1.0.bin https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/voices-v1.0.bin
```

---

## 💻 Usage

### 1. Preparing Background B-Roll Clips
If you have a long background video (e.g. gameplay or satisfying footage), split it into fixed-duration segment clips (e.g., 60 seconds):

```bash
python clips/split_video.py clips/fullClip.mp4 -d 60 -o clips/segments
```

### 2. Batch Processing Video Generation
Place your narration scripts as `.txt` files inside the `scripts/` folder (e.g., `scripts/script_01.txt`), then run:

```bash
python run_batch.py --scripts-dir scripts --out-dir final
```

Rendered videos will be saved to `final/script_01.mp4`.

### 3. Auto-Captioning Existing Videos (Single File & Batch)
To take any existing video (vertical 9:16, horizontal 16:9, square, etc.) and generate a captioned version with word-level animated subtitles:

```bash
# Single video file (default bottom captions)
python caption_video.py my_video.mp4 --out-dir captioned_videos

# Single video file with custom position (top, middle, or bottom)
python caption_video.py my_video.mp4 --out captioned_videos/output.mp4 --position middle

# Batch folder of videos with top captions
python caption_video.py path/to/video_folder --out-dir captioned_videos --position top
```

### 4. Auto Content Clipping from Long-Form Videos (LLM Scored + Smart Reframe)
Extract high-scoring standalone shorts from a long-form landscape video (podcast, interview, presentation). Requires `GEMINI_API_KEY` set in your `.env` file or environment.

```bash
# Auto-clip single long video (extracts all clips with virality score >= 6)
python clip_video.py podcast.mp4 --out-dir clipped_videos

# Auto-clip with custom duration range (30-60s) and score threshold
python clip_video.py long_video.mp4 --min-duration 30 --max-duration 60 --score-threshold 7

# Limit to top 3 clips max and force center reframe instead of face detection
python clip_video.py long_video.mp4 --top-n 3 --reframe center
```

# Auto-clip with face-detection tracking crop
python clip_video.py long_video.mp4 --reframe face --score-threshold 7

# Auto-clip with black letterbox bars or static center crop
python clip_video.py long_video.mp4 --reframe fit
python clip_video.py long_video.mp4 --reframe center
```

**Reframe Layout Options (`--reframe`):**
* `fit_blur` *(default)*: Scales 16:9 video to fit width with a heavily blurred background filling 9:16.
* `fit`: Scales 16:9 video to fit width with solid black letterbox bars top and bottom.
* `face`: Crops 9:16 portrait slice centered dynamically on the speaker's face (using OpenCV).
* `center`: Static 9:16 center crop.



---

## 🧩 Running Individual Engine Services

You can also run individual services independently from the CLI:

### Voice Generation
```bash
python -m shorts_engine.services.voice_service scripts/script_01.txt _work/audio/script_01.wav --voice af_heart
```

### Caption Subtitle Generation
```bash
python -m shorts_engine.services.caption_service _work/audio/script_01.wav _work/captions/script_01.ass --device cpu
```

### Video Assembly
```bash
python -m shorts_engine.services.assembly_service clips/segments/fullClip_000.mp4 _work/audio/script_01.wav _work/captions/script_01.ass final/script_01.mp4
```

### B-Roll Selection
```bash
python -m shorts_engine.services.footage_service _work/footage/broll.mp4
```

---

## 🐍 Python API Integration Example

You can easily consume `shorts_engine` programmatically in Python applications, FastAPI servers, or background worker queues:

```python
from pathlib import Path
from shorts_engine import (
    ShortsPipelineEngine,
    RenderJobConfig,
    CaptionStyleConfig,
    VideoResolution,
)

# Initialize engine & pre-warm AI models into RAM
engine = ShortsPipelineEngine()
engine.pre_warm()

# Configure job
config = RenderJobConfig(
    job_id="script_01",
    script_text="Did you know that honey never spoils? Archeologists found 3000 year old honey in Egyptian tombs!",
    output_path=Path("final/script_01.mp4"),
    caption_style=CaptionStyleConfig(
        font_name="Impact",
        position="bottom",
        highlight_color_ass="&H0000D7FF&",  # Yellow active word highlight
    ),
    resolution=VideoResolution(width=1080, height=1920),
)

# Execute job with real-time progress callbacks
def on_progress(event):
    print(f"[{event.progress}%] {event.stage.value}: {event.message}")

output = engine.process_render_job(config, on_progress=on_progress)
print(f"Rendered video saved to: {output}")
```

---

## 📄 License & Credits

* **Kokoro-82M**: Apache 2.0 (Commercial-safe TTS model)
* **faster-whisper**: MIT License
* **FFmpeg**: LGPL / GPL

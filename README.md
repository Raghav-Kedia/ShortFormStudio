# 🎬 Short-Form Studio

An automated, local-first **YouTube Shorts / TikTok / Reels video generation studio** written in Python and React.

`ShortFormStudio` turns plain text scripts or long-form videos (local files or **direct YouTube links**) into complete, professionally captioned, vertical (9:16) videos and full transcriptions using state-of-the-art open-source AI models (`Kokoro-82M`, `faster-whisper`, `Gemini AI`, `yt-dlp`) and FFmpeg hardware acceleration. It features a modern FastAPI backend with real-time WebSockets, SQLite job persistence, a dark glassmorphic React/Vite web studio dashboard, and CLI batch utilities.

---

## 🌟 Key Features

* 🔗 **Direct YouTube Link Integration**: Paste any YouTube video or podcast URL (up to 2 hours) directly into the **Transcribe** or **AutoClip** studio without needing manual file downloads. Includes instant metadata previews (thumbnail, title, duration, channel) and automatic temporary file cleanup.
* 🌐 **Production Web Studio & Dashboard**: Built with FastAPI, WebSockets, SQLite, and a dark glassmorphic React + Vite frontend dashboard.
* 🎙️ **Local TTS Voiceover Generation**: Uses `Kokoro-82M` (via `kokoro-onnx`) running on CPU for high-quality speech synthesis without consuming GPU memory.
* 📝 **Automated Word-Level Captions**: Utilizes `faster-whisper` (`small` int8 model with `beam_size=1` and `vad_filter=True`) to generate animated, styled `.ass` subtitles with word-by-word active highlighting and vertical bounce animation.
* 🗣️ **AI Media Transcription & Translation Studio**: Transcribe video or audio files/YouTube links across 99+ languages into raw text, SRT, VTT, and timestamped JSON, with auto-translation to English (`task="translate"`).
* ✂️ **AI Content Auto-Clipping & 9:16 Smart Reframing**: Automatically segment long podcasts/interviews using Gemini LLM virality scoring (1-10) and reframe horizontally to 9:16 vertical shorts using OpenCV (face-tracking, fit+blur, letterbox, or center crop).
* ⚡ **High Performance & Model Pre-Warming**: Built-in singleton model caching and pre-warming (`VoiceService`, `CaptionService`), delivering up to **61% faster TTS** and **10x faster caption generation**.
* 🎬 **Dual-Mode B-Roll Studio**: Bulk upload pre-cut background segments or slice long gameplay/satisfying videos into 60s segments on-demand (`SplitService`).
* 📦 **One-Click Bulk ZIP Downloads**: Automatically package and download extracted viral short clips in a single `.zip` archive.
* ⚙️ **GPU Hardware-Accelerated Assembly**: Assembles video, voiceover, and burned-in captions using NVIDIA NVENC (`h264_nvenc`), with automatic fallback to CPU (`libx264`).

---

## 🏗️ System Architecture & Workflow

```
                        ┌─────────────────────────┐
                        │    Input Source         │
                        │(Script, File, YouTube) │
                        └────────────┬────────────┘
                                     │
              ┌──────────────────────┼──────────────────────┐
              ▼                      ▼                      ▼
    ┌──────────────────┐   ┌──────────────────┐   ┌──────────────────┐
    │   VoiceService   │   │  YouTubeService  │   │  FootageService  │
    │(Kokoro TTS, CPU) │   │ (yt-dlp Streamer)│   │ (B-Roll Segment) │
    └─────────┬────────┘   └─────────┬────────┘   └─────────┬────────┘
              │                      │                      │
              ▼                      ▼                      │
    ┌──────────────────┐   ┌──────────────────┐             │
    │  CaptionService  │   │   ClipService    │             │
    │ (faster-whisper) │   │(GeminiVirality+CV│             │
    └─────────┬────────┘   └─────────┬────────┘             │
              │                      │                      │
              └──────────────────────┼──────────────────────┘
                                     ▼
                        ┌─────────────────────────┐
                        │     AssemblyService     │
                        │ (FFmpeg GPU / CPU)      │
                        └────────────┬────────────┘
                                     ▼
                        ┌─────────────────────────┐
                        │    Final 9:16 Video     │
                        │    (final / clipped)    │
                        └─────────────────────────┘
```

---

## 📁 Repository Structure

```
ShortFormStudio/
├── backend/                        # FastAPI REST API & WebSocket service
│   ├── main.py                     # App entry point, CORS & static mount
│   ├── models/
│   │   └── api_models.py           # API Pydantic schemas
│   ├── routers/                    # Endpoints (jobs, library, settings, downloads, transcribe, youtube)
│   │   ├── transcribe.py           # Standalone file & YouTube transcription
│   │   └── youtube.py              # YouTube video metadata preview endpoint
│   ├── services/                   # Job queue & SQLite JobStore persistence
│   └── ws/
│       └── progress.py             # WebSocket real-time progress manager
├── frontend/                       # React + Vite Web Studio UI
│   ├── src/
│   │   ├── pages/                  # Dashboard, CreateShort, AutoCaption, AutoClip, Transcribe, BrollLibrary, Settings
│   │   ├── components/             # JobCard, ProgressBar, VideoModal, Sidebar, Header
│   │   ├── hooks/
│   │   │   └── useJobSocket.ts     # Real-time WebSocket hook
│   │   └── api.ts                  # REST API client
│   └── vite.config.ts
├── shorts_engine/                  # Core Python Engine Package
│   ├── config.py                   # Central Settings & Pydantic PipelineSettings
│   ├── models.py                   # Domain Data Models (Job, CaptionStyleConfig, Events)
│   ├── pipeline.py                 # ShortsPipelineEngine orchestrator
│   └── services/
│       ├── youtube_service.py      # yt-dlp YouTube audio/video downloading service
│       ├── voice_service.py        # Kokoro-82M TTS voiceover service
│       ├── caption_service.py      # Whisper ASS captioning & full transcription service
│       ├── footage_service.py      # B-Roll selection service
│       ├── assembly_service.py     # FFmpeg GPU/CPU video assembly service
│       ├── clip_service.py         # Gemini LLM auto-clipping & reframing service
│       └── split_service.py        # Video segment splitting service
├── clips/                          # Background B-roll clip library
│   └── segments/                   # Library of cut background clips (.mp4)
├── scripts/                        # Input script text files (.txt)
├── final/                          # Destination folder for rendered output videos
├── captioned_videos/               # Destination folder for auto-captioning outputs
├── clipped_videos/                 # Destination folder for auto-clipping outputs
├── start.py                        # Single-command launcher script
├── run_batch.py                    # CLI batch script-to-video processor
├── caption_video.py                # CLI video auto-captioning tool
├── clip_video.py                   # CLI video auto-clipping tool
├── jobs.db                         # SQLite job persistence database
├── requirements.txt                # Python dependencies (includes yt-dlp)
├── Dockerfile                      # Multi-stage Docker build config
├── docker-compose.yml              # Self-hosting Docker Compose setup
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

## 🐳 Docker Plug & Play (Self-Hosting)

The fastest and easiest way to self-host `ShortFormStudio` is with Docker Compose. Everything (Node.js React UI, Python FastAPI, FFmpeg, `yt-dlp`, Kokoro TTS models) is pre-packaged into a single container.

### 1. Start Container
```bash
# Clone the repository
git clone https://github.com/Raghav-Kedia/ShortFormStudio.git
cd ShortFormStudio

# Set optional Gemini API key for auto-clipping
cp .env.example .env

# Launch container
docker compose up -d
```

### 2. Access Web Studio
- 🎬 **Web Studio Dashboard & API**: Open `http://localhost:8000` in your browser.

---

## 🚀 Native Local Development

### 1. Prerequisites
* **Python 3.10+** installed
* **Node.js 18+ & npm** installed
* **FFmpeg** installed and accessible in system `PATH` (with NVIDIA NVENC support recommended).

### 2. Setup Virtual Environment & Dependencies
```bash
python -m venv .venv

# Windows (PowerShell)
.\.venv\Scripts\Activate.ps1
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

### 4. Launch the Web Studio
Start both the FastAPI backend server and React web dashboard in one command:

```bash
python start.py
```

- 🎬 **Web Studio Dashboard**: `http://localhost:5173`
- ⚙️ **FastAPI REST API & Docs**: `http://localhost:8000/docs`

---

## 💻 CLI & Scripting Usage

### 1. Batch Processing Scripts to Videos
Place your narration scripts as `.txt` files inside `scripts/`, then run:

```bash
python run_batch.py --scripts-dir scripts --out-dir final
```

### 2. Auto-Captioning Existing Videos
```bash
# Single video file (default bottom captions)
python caption_video.py my_video.mp4 --out-dir captioned_videos

# Single video file with custom position
python caption_video.py my_video.mp4 --out captioned_videos/output.mp4 --position middle
```

### 3. Auto Content Clipping from Long Videos (LLM Scored + Smart Reframe)
Requires `GEMINI_API_KEY` set in your `.env` file.

```bash
# Auto-clip single long video (extracts clips with score >= 6)
python clip_video.py podcast.mp4 --out-dir clipped_videos

# Custom duration (30-60s) and score threshold
python clip_video.py long_video.mp4 --min-duration 30 --max-duration 60 --score-threshold 7

# Face detection tracking crop
python clip_video.py long_video.mp4 --reframe face --score-threshold 7
```

**Reframe Layout Options (`--reframe`):**
* `fit_blur` *(default)*: Scales 16:9 video to fit width with a heavily blurred background filling 9:16.
* `fit`: Scales 16:9 video to fit width with solid black letterbox bars top and bottom.
* `face`: Crops 9:16 portrait slice centered dynamically on the speaker's face (using OpenCV).
* `center`: Static 9:16 center crop.

---

## 🐍 Python API Integration Example

You can consume `shorts_engine` programmatically in Python applications or background worker queues:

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
    script_text="Did you know that honey never spoils? Archaeologists found 3000 year old honey in Egyptian tombs!",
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
* **yt-dlp**: Unlicense
* **FFmpeg**: LGPL / GPL

# 🎬 ShortsPipeline

An automated, local-first **YouTube Shorts / TikTok / Reels video generation studio** written in Python and React.

`ShortsPipeline` turns plain text scripts into complete, professionally captioned, vertical (9:16) videos using state-of-the-art open-source AI models and FFmpeg hardware acceleration. It features a modern FastAPI backend with real-time WebSockets, SQLite job persistence, a dark glassmorphic React/Vite web studio dashboard, and CLI batch utilities.

---

## 🌟 Key Features

* 🌐 **Production Web Studio & Dashboard**: Built with FastAPI, WebSockets, SQLite, and a dark glassmorphic React + Vite frontend dashboard.
* 🎙️ **Local TTS Voiceover Generation**: Uses `Kokoro-82M` (via `kokoro-onnx`) running on CPU for high-quality speech synthesis without consuming GPU memory.
* 📝 **Automated Word-Level Captions**: Utilizes `faster-whisper` (`small` int8 model with `beam_size=1` and `vad_filter=True`) to generate animated, styled `.ass` subtitles with word-by-word active highlighting and vertical bounce animation.
* ⚡ **High Performance & Model Pre-Warming**: Built-in singleton model caching and pre-warming (`VoiceService`, `CaptionService`), delivering up to **61% faster TTS** and **10x faster caption generation**.
* 🎬 **Bulk B-Roll Library Management**: Upload single or multiple background video clips (`.mp4`, `.mov`) directly from the UI into the local clip pool (`clips/segments/`).
* 📦 **One-Click Bulk ZIP Downloads**: Automatically package and download extracted viral short clips in a single `.zip` archive.
* ⚙️ **GPU Hardware-Accelerated Assembly**: Assembles video, voiceover, and burned-in captions using NVIDIA NVENC (`h264_nvenc`), with automatic fallback to CPU (`libx264`).
* 🧠 **Built-in AI Scriptwriting Skill**: Includes an AI agent skill (`.agents/skills/script_writing/SKILL.md`) structured around viral retention psychology, 3-second hooks, body beat pacing, and CTAs.

---

## 🏗️ System Architecture & Workflow

```
               ┌────────────────────────┐
               │    Plain Text Script   │
               │   (Web UI or scripts/) │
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
├── backend/                        # FastAPI REST API & WebSocket service
│   ├── main.py                     # App entry point, CORS & static mount
│   ├── models/api_models.py        # API Pydantic schemas
│   ├── routers/                    # Endpoints (jobs, library, settings, downloads)
│   ├── services/                   # Job queue & SQLite JobStore persistence
│   └── ws/progress.py              # WebSocket real-time progress manager
├── frontend/                       # React + Vite Web Studio UI
│   ├── src/
│   │   ├── pages/                  # Dashboard, CreateShort, AutoCaption, AutoClip, BrollLibrary, Settings
│   │   ├── components/             # JobCard, ProgressBar, VideoModal, Sidebar, Header
│   │   ├── hooks/useJobSocket.ts   # Real-time WebSocket hook
│   │   └── api.ts                  # REST API client
│   └── vite.config.ts
├── shorts_engine/                  # Core Python Engine Package
│   ├── config.py                   # Central Settings & Pydantic PipelineSettings
│   ├── models.py                   # Domain Data Models (Job, CaptionStyleConfig, Events)
│   ├── pipeline.py                 # ShortsPipelineEngine orchestrator
│   └── services/                   # VoiceService, CaptionService, FootageService, AssemblyService, ClipService
├── clips/                          # Background B-roll clip library
│   └── segments/                   # Library of cut background clips (.mp4)
├── scripts/                        # Input script text files (.txt)
├── final/                          # Destination folder for rendered output videos
├── start.py                        # Single-command launcher script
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

## 🚀 Quick Start (Web Studio)

### 1. Prerequisites
* **Python 3.10+** installed
* **Node.js 18+ & npm** installed
* **FFmpeg** installed and accessible in system `PATH` (with NVIDIA NVENC support recommended).

### 2. Setup Virtual Environment & Dependencies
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

## 📄 License & Credits

* **Kokoro-82M**: Apache 2.0 (Commercial-safe TTS model)
* **faster-whisper**: MIT License
* **FFmpeg**: LGPL / GPL

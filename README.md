# 🎬 ShortsPipeline

An automated, local-first **YouTube Shorts / TikTok / Reels video generation pipeline** written in Python. 

`ShortsPipeline` turns plain text scripts into complete, professionally captioned, vertical (9:16) videos using state-of-the-art open-source AI models and FFmpeg hardware acceleration. It is specifically optimized to run efficiently on entry-level / budget hardware (e.g., **4GB VRAM GPU**, **16GB RAM**, standard CPU) with zero external cloud API dependencies.

---

## 🌟 Key Features

* 🎙️ **Local TTS Voiceover Generation**: Uses `Kokoro-82M` (via `kokoro-onnx`) running on CPU for high-quality speech synthesis without consuming GPU memory.
* 📝 **Automated Word-Level Captions**: Utilizes `faster-whisper` (`small` int8 model) to generate animated, styled `.ass` subtitles with word-by-word active highlighting and vertical bounce animation.
* 🎬 **Randomized B-Roll Selection**: Automatically pulls and loops background video segments from a local clip library (`clips/segments/`).
* ⚡ **GPU Hardware-Accelerated Assembly**: Assembles video, voiceover, and burned-in captions using NVIDIA NVENC (`h264_nvenc`), with seamless automatic fallback to CPU (`libx264`).
* 📦 **Batch Processing CLI**: Converts entire folders of `.txt` script files into rendered `.mp4` videos in one command (`run_batch.py`).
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
  │  pipeline.voice    │      │  pipeline.footage  │
  │  (Kokoro TTS, CPU) │      │  (Random Clip Pick)│
  └──────────┬─────────┘      └──────────┬─────────┘
             │                           │
             ▼                           │
  ┌────────────────────┐                 │
  │ pipeline.captions  │                 │
  │ (faster-whisper)   │                 │
  └──────────┬─────────┘                 │
             │                           │
             └─────────────┬─────────────┘
                           ▼
              ┌────────────────────────┐
              │   pipeline.assemble    │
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
├── pipeline/
│   ├── __init__.py
│   ├── voice.py                    # Text-to-Speech via Kokoro-82M ONNX (CPU)
│   ├── footage.py                  # Random clip selector from clips/segments
│   ├── captions.py                 # ASS animated subtitle generator via faster-whisper
│   └── assemble.py                 # 9:16 Video assembly via FFmpeg (NVENC/libx264)
├── clips/
│   ├── fullClip.mp4                # Raw background video file
│   ├── split_video.py              # Tool to split long videos into segment clips
│   └── segments/                   # Library of cut background clips (.mp4)
├── scripts/                        # Input script files (.txt)
├── final/                          # Destination folder for rendered output videos
├── captioned_videos/               # Destination folder for video auto-captioning outputs
├── _work/                          # Temporary working directory for intermediate files
├── run_batch.py                    # Main batch orchestrator entry point
├── caption_video.py                # Video auto-captioning CLI (single file & batch mode)
├── requirements.txt                # Python dependencies
├── kokoro-v1.0.onnx                # Kokoro ONNX model binary
└── voices-v1.0.bin                 # Kokoro voice embeddings binary
```
```

---

## 🛠️ Hardware Budget & Resource Strategy

This pipeline is engineered to run smoothly on constrained consumer hardware (e.g., GTX 1650 4GB VRAM):

| Component | Execution Unit | Memory / Resource Footprint | Rationale |
| :--- | :--- | :--- | :--- |
| **Voice (Kokoro-82M)** | CPU | System RAM (~300MB) | Keeps VRAM free for encoding |
| **Captions (Whisper Small)**| CPU (`int8`) | System RAM (~1GB) | Fast execution without VRAM lockup |
| **Assembly (FFmpeg)** | GPU NVENC | Dedicated NVENC HW Chip | NVENC operates independently of CUDA cores/VRAM |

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

---

## 🧩 Running Individual Pipeline Modules

You can also run individual pipeline stages independently from the CLI:

### Voice Generation
```bash
python -m pipeline.voice scripts/script_01.txt _work/audio/script_01.wav --voice af_heart
```

### Caption Subtitle Generation
```bash
python -m pipeline.captions _work/audio/script_01.wav _work/captions/script_01.ass --device cpu
```

### Video Assembly
```bash
python -m pipeline.assemble clips/segments/fullClip_000.mp4 _work/audio/script_01.wav _work/captions/script_01.ass final/script_01.mp4
```

---

## 📄 License & Credits

* **Kokoro-82M**: Apache 2.0 (Commercial-safe TTS model)
* **faster-whisper**: MIT License
* **FFmpeg**: LGPL / GPL

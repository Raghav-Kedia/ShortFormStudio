# ==========================================
# Stage 1: Build React Frontend
# ==========================================
FROM node:20-alpine AS frontend-build
WORKDIR /app/frontend

COPY frontend/package*.json ./
RUN npm ci

COPY frontend/ ./
RUN npm run build

# ==========================================
# Stage 2: Production Python Runtime
# ==========================================
FROM python:3.10-slim AS runtime

# Set environment variables
ENV PYTHONUNBUFFERED=1 \
    DEBIAN_FRONTEND=noninteractive

# Install system dependencies (FFmpeg, libsndfile, curl, ca-certificates)
RUN apt-get update && apt-get install -y --no-install-recommends \
    ffmpeg \
    libsndfile1 \
    curl \
    ca-certificates \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app

# Install Python dependencies (including yt-dlp, faster-whisper, kokoro-onnx, fastapi)
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Pre-download Kokoro ONNX Model Weights & Voice Embeddings during build
RUN curl -L -o kokoro-v1.0.onnx https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/kokoro-v1.0.onnx && \
    curl -L -o voices-v1.0.bin https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/voices-v1.0.bin

# Copy Application Backend & Engine Code
COPY backend/ ./backend/
COPY shorts_engine/ ./shorts_engine/
COPY start.py run_batch.py caption_video.py clip_video.py ./

# Create default storage directories
RUN mkdir -p final captioned_videos clipped_videos clips/segments uploads scripts _work

# Copy built React frontend static assets from Stage 1
COPY --from=frontend-build /app/frontend/dist ./frontend/dist

# Expose Web Studio API & Dashboard Port
EXPOSE 8000

# Launch Uvicorn ASGI Server
CMD ["uvicorn", "backend.main:app", "--host", "0.0.0.0", "--port", "8000"]

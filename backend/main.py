"""
Main FastAPI Application entry point for ShortsPipeline Web Application.
"""
import asyncio
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from shorts_engine import ShortsPipelineEngine
from shorts_engine.config import settings
from backend.routers import jobs, clips_library, settings as settings_router, downloads, transcribe, youtube
from backend.ws.progress import ws_manager
from backend.services.job_queue import job_queue_manager


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup actions
    loop = asyncio.get_running_loop()
    ws_manager.set_loop(loop)
    
    # Pre-warm AI models into memory in background thread
    def _prewarm():
        engine = ShortsPipelineEngine()
        engine.pre_warm()

    loop.run_in_executor(None, _prewarm)
    yield
    # Shutdown actions
    job_queue_manager.executor.shutdown(wait=False)


app = FastAPI(
    title="ShortsPipeline API",
    description="Automated local AI video generation pipeline API",
    version="1.0.0",
    lifespan=lifespan,
)

# Enable CORS for local dev servers (e.g. Vite on port 5173 / 3000)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Mount Routers
app.include_router(jobs.router)
app.include_router(jobs.ws_router)
app.include_router(clips_library.router)
app.include_router(settings_router.router)
app.include_router(downloads.router)
app.include_router(transcribe.router)
app.include_router(youtube.router)

# Serve built React frontend static assets if frontend/dist exists
frontend_dist = settings.root_dir / "frontend" / "dist"
if frontend_dist.exists():
    app.mount("/", StaticFiles(directory=str(frontend_dist), html=True), name="frontend")


@app.get("/api/health")
async def health_check():
    return {"status": "ok", "app": "ShortsPipeline"}

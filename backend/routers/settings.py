"""
FastAPI Router for System Settings & Diagnostics.
"""
import os
from pathlib import Path
from fastapi import APIRouter
from dotenv import set_key, load_dotenv

from shorts_engine.config import settings, ROOT_DIR
from shorts_engine.services.assembly_service import AssemblyService
from backend.models.api_models import SettingsResponse, UpdateSettingsRequest

router = APIRouter(prefix="/api/settings", tags=["Settings"])


@router.get("", response_model=SettingsResponse)
async def get_settings():
    gemini_key = os.environ.get("GEMINI_API_KEY", "").strip()
    return SettingsResponse(
        gemini_api_key_set=bool(gemini_key and len(gemini_key) > 5),
        default_voice=settings.default_voice,
        kokoro_model_exists=settings.kokoro_model_path.exists(),
        kokoro_voices_exists=settings.kokoro_voices_path.exists(),
        whisper_model_size=settings.whisper_model_size,
        nvenc_available=AssemblyService.nvenc_available(),
    )


@router.put("", response_model=SettingsResponse)
async def update_settings(req: UpdateSettingsRequest):
    env_file = ROOT_DIR / ".env"
    if req.gemini_api_key is not None:
        os.environ["GEMINI_API_KEY"] = req.gemini_api_key.strip()
        set_key(env_file, "GEMINI_API_KEY", req.gemini_api_key.strip())

    if req.default_voice is not None:
        settings.default_voice = req.default_voice.strip()

    load_dotenv(env_file, override=True)
    return await get_settings()

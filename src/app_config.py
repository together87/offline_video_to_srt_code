import os
import sys
from pathlib import Path


def get_app_root() -> Path:
    if getattr(sys, "frozen", False):
        return Path(sys.executable).resolve().parent
    return Path(__file__).resolve().parent.parent


APP_ROOT = get_app_root()
OUTPUT_DIR = APP_ROOT / "output"
TOOLS_DIR = APP_ROOT / "tools"
MODELS_DIR = APP_ROOT / "models"

if os.name == "nt":
    FFMPEG_EXE = TOOLS_DIR / "ffmpeg" / "ffmpeg.exe"
else:
    FFMPEG_EXE = TOOLS_DIR / "ffmpeg" / "ffmpeg"

MODEL_DIR = MODELS_DIR / "faster-whisper-small"
MODEL_BIN = MODEL_DIR / "model.bin"

APP_NAME = "Offline Video to SRT"
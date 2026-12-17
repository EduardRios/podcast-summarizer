import os
from pathlib import Path

from dotenv import load_dotenv

load_dotenv()

BASE_DIR = Path(__file__).parent.parent
STORAGE_DIR = Path(os.getenv("STORAGE_PATH", BASE_DIR / "storage"))
FRONTEND_URL = os.getenv("FRONTEND_URL", "http://localhost:5173")

# "auto" uses a supported graphics card when there is one, and the CPU otherwise.
WHISPER_MODEL = os.getenv("WHISPER_MODEL", "small")
WHISPER_DEVICE = os.getenv("WHISPER_DEVICE", "auto")

# How many model layers run on the graphics card. 0 uses the CPU only.
GPU_LAYERS = int(os.getenv("GPU_LAYERS", "0"))

UPLOADS_DIR = STORAGE_DIR / "uploads"
TRANSCRIPTS_DIR = STORAGE_DIR / "transcripts"
CLEANED_DIR = STORAGE_DIR / "cleaned_transcripts"
EXPLANATIONS_DIR = STORAGE_DIR / "explanations"
MODELS_DIR = STORAGE_DIR / "models"
TASKS_DIR = STORAGE_DIR / "tasks"

for folder in (UPLOADS_DIR, TRANSCRIPTS_DIR, CLEANED_DIR, EXPLANATIONS_DIR, MODELS_DIR, TASKS_DIR):
    folder.mkdir(parents=True, exist_ok=True)

# backend/src/config.py
import os
from pathlib import Path
from dotenv import load_dotenv

# ENV
load_dotenv()

# Base dir
BASE_DIR = Path(__file__).parent.parent

# storage //still dont have .env
STORAGE_DIR = Path(os.getenv("STORAGE_PATH", BASE_DIR / "storage"))

# Folders
UPLOADS_DIR = STORAGE_DIR / "uploads"
TRANSCRIPTS_DIR = STORAGE_DIR / "transcripts"
CLEANED_DIR = STORAGE_DIR / "cleaned_transcripts"
EXPLANATIONS_DIR = STORAGE_DIR / "explanations"
MODELS_DIR = STORAGE_DIR / "models"
TASKS_DIR = STORAGE_DIR / "tasks"
AUDIO_DIR = STORAGE_DIR / "audio"

# Make sure they exist
for folder in (UPLOADS_DIR, TRANSCRIPTS_DIR, CLEANED_DIR, EXPLANATIONS_DIR, MODELS_DIR ,TASKS_DIR,AUDIO_DIR):
    folder.mkdir(parents=True, exist_ok=True)

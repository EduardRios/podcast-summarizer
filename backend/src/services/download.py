import os
import subprocess
import sys
from pathlib import Path

from ..config import UPLOADS_DIR

# Optional: some videos need a cookies file. Never commit it.
COOKIES_FILE = os.getenv("YTDLP_COOKIES")

def download_audio(task_id: str, url: str) -> Path:
    output_path = UPLOADS_DIR / f"{task_id}.mp3"

    cmd = [
        sys.executable, "-m", "yt_dlp",
        "--no-playlist",
        "--extract-audio",
        "--audio-format", "mp3",
        url,
        "-o", f"{UPLOADS_DIR}/{task_id}.%(ext)s"
    ]

    if COOKIES_FILE:
        cmd += ["--cookies", COOKIES_FILE]

    try:
        subprocess.run(cmd, check=True)
    except subprocess.CalledProcessError as e:
        raise RuntimeError("Failed to download audio") from e

    return output_path

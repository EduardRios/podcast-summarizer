from functools import lru_cache
from pathlib import Path

from ..config import TRANSCRIPTS_DIR, WHISPER_DEVICE, WHISPER_MODEL


@lru_cache(maxsize=1)
def load_whisper():
    from faster_whisper import WhisperModel

    return WhisperModel(WHISPER_MODEL, device=WHISPER_DEVICE)


def transcribe_audio(task_id: str, audio_path: Path) -> Path:
    segments, _ = load_whisper().transcribe(str(audio_path), beam_size=5)
    text = " ".join(segment.text.strip() for segment in segments)

    transcript_path = TRANSCRIPTS_DIR / f"{task_id}.txt"
    transcript_path.write_text(text, encoding="utf-8")
    return transcript_path

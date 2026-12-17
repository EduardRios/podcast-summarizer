from pathlib import Path
from faster_whisper import WhisperModel
from ..config import TRANSCRIPTS_DIR

#Loads model
model = WhisperModel(
    model_size_or_path="small",     #"base", "medium", "large-v2"
    device="cuda",
    compute_type="float16"
)

def transcribe_audio(task_id: str, audio_path: Path) -> Path:

    TRANSCRIPTS_DIR.mkdir(parents=True, exist_ok=True)

    transcript_path = TRANSCRIPTS_DIR / f"{task_id}.txt"

    # transcribes
    segments, info = model.transcribe(
        str(audio_path),
        beam_size=5,
        word_timestamps=False
    )

    # Joins segments
    full_text = "\n".join([segment.text for segment in segments])

    # saves text
    transcript_path.write_text(full_text, encoding="utf-8")
    return transcript_path

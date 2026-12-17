import re
from pathlib import Path
from ..config import CLEANED_DIR

BLACKLIST = [
    "sponsored by", "brought to you by",
    "like and subscribe", "premium course", "checkout link below",
    "sign up", "free introduction", "leave a like", "support our sponsors"
]

FILLERS = re.compile(r"^(um+|uh+|you know\.?)$", re.IGNORECASE)

SENTENCE_SPLIT = re.compile(r'(?<=[\.\?\!]) +')

def clean_transcript_file(task_id: str, raw_path: Path) -> Path:
    CLEANED_DIR.mkdir(parents=True, exist_ok=True)
    clean_path = CLEANED_DIR / f"{task_id}.txt"
    text = raw_path.read_text(encoding="utf-8")

    sentences = SENTENCE_SPLIT.split(text)

    clean_sents = []
    for sent in sentences:
        s = sent.strip()
        if not s:
            continue

        low = s.lower()

        if any(tok in low for tok in ("http://", "https://", "www.")):
            continue

        if any(blk in low for blk in BLACKLIST):
            continue

        if FILLERS.match(low):
            continue

        clean_sents.append(s)

    clean_text = " ".join(clean_sents)
    clean_path.write_text(clean_text, encoding="utf-8")
    return clean_path
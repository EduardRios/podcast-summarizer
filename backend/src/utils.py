import json
import re

from .config import TASKS_DIR


def load_task(task_id: str) -> dict | None:
    path = TASKS_DIR / f"{task_id}.json"
    if not path.exists():
        return None
    return json.loads(path.read_text(encoding="utf-8"))


def update_task(task_id: str, **changes) -> None:
    """Saves the changes to disk, so tasks survive a server restart."""
    task = {**(load_task(task_id) or {}), **changes}
    path = TASKS_DIR / f"{task_id}.json"
    # Replace the file in one step, so a reader never sees half of it.
    temporary = path.with_suffix(".tmp")
    temporary.write_text(json.dumps(task, ensure_ascii=False, indent=2), encoding="utf-8")
    temporary.replace(path)


def clean_json_response(response: str) -> list[str]:
    """Reads a JSON list from a model's answer, which may be wrapped in Markdown."""
    response = re.sub(r"^```(json)?", "", response.strip(), flags=re.MULTILINE).strip()
    try:
        data = json.loads(response)
    except json.JSONDecodeError:
        return []
    if not isinstance(data, list):
        return []
    return [str(item).strip() for item in data if item]


def sample_text(text: str, max_chars: int = 9000, parts: int = 6) -> str:
    """Shortens a long text to evenly spaced excerpts that fit in the model's memory."""
    if len(text) <= max_chars:
        return text
    size = max_chars // parts
    gap = (len(text) - size) / (parts - 1)
    return "\n[...]\n".join(text[int(i * gap) : int(i * gap) + size] for i in range(parts))

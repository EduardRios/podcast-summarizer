from typing import TypedDict
import json
from .config import TASKS_DIR
import re


class TaskInfo(TypedDict, total=False):
    status: str        # actual status
    audio_url: str     # audio URL when finished

# Dictionary in memory: task_id -> TaskInfo
task_store: dict[str, TaskInfo] = {}

def save_task_meta(task_id: str, info: dict):
    path = TASKS_DIR / f"{task_id}.json"
    with open(path, "w", encoding="utf-8") as f:
        json.dump(info, f, default=str, ensure_ascii=False, indent=2)

def load_task_meta(task_id: str) -> dict | None:
    path = TASKS_DIR / f"{task_id}.json"
    if not path.exists():
        return None
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)

def clean_json_response(response: str) -> list:
    """Cleans a JSON response from an LLM that may be wrapped in markdown."""
    # Remove markdown code blocks
    response = re.sub(r'^```json', '', response, flags=re.MULTILINE)
    response = re.sub(r'^```', '', response, flags=re.MULTILINE)
    response = response.strip()

    try:
        data = json.loads(response)
        if isinstance(data, list):
            return [str(item).strip() for item in data if item]
        else:
            # It's valid JSON, but not what we want.
            return []
    except json.JSONDecodeError:
        # The JSON is still malformed.
        return []

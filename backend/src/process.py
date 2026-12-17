import logging
import uuid
from pathlib import Path

from fastapi import APIRouter, BackgroundTasks, HTTPException

from .models import ProcessRequest, ProcessResponse, StatusResponse
from .services.clean import clean_transcript_file
from .services.download import download_audio
from .services.explain import explain_summary
from .services.extract_topics import extract_topics
from .services.transcribe import transcribe_audio
from .utils import load_task, update_task

logger = logging.getLogger(__name__)
router = APIRouter()


@router.post("/process", response_model=ProcessResponse)
def start_process(req: ProcessRequest, background_tasks: BackgroundTasks):
    task_id = uuid.uuid4().hex
    update_task(task_id, status="pending")
    background_tasks.add_task(run_pipeline, task_id, str(req.url))
    return {"task_id": task_id}


@router.get("/status/{task_id}", response_model=StatusResponse)
def get_status(task_id: uuid.UUID):
    return {"task_id": task_id.hex, **find_task(task_id.hex)}


@router.post("/explain/{task_id}", response_model=ProcessResponse)
def explain_again(task_id: uuid.UUID, background_tasks: BackgroundTasks):
    """Writes a new explanation without repeating the download and transcription."""
    task = find_task(task_id.hex)
    if "clean_path" not in task:
        raise HTTPException(409, "This task has no transcript yet")
    update_task(task_id.hex, status="pending", error=None)
    background_tasks.add_task(run_explanation, task_id.hex, Path(task["clean_path"]))
    return {"task_id": task_id.hex}


def find_task(task_id: str) -> dict:
    task = load_task(task_id)
    if task is None:
        raise HTTPException(404, "Task not found")
    return task


def run_pipeline(task_id: str, url: str):
    try:
        update_task(task_id, status="downloading")
        audio_path = download_audio(task_id, url)

        update_task(task_id, status="transcribing")
        transcript_path = transcribe_audio(task_id, audio_path)

        update_task(task_id, status="cleaning")
        clean_path = clean_transcript_file(task_id, transcript_path)
        update_task(task_id, clean_path=str(clean_path))
    except Exception:
        fail(task_id)
        return
    run_explanation(task_id, clean_path)


def run_explanation(task_id: str, clean_path: Path):
    try:
        update_task(task_id, status="finding topics")
        topics = extract_topics(clean_path.read_text(encoding="utf-8"))
        if not topics:
            raise ValueError("The model returned no topics")

        update_task(task_id, status="explaining", topics=topics)
        explanation_path = explain_summary(task_id, clean_path, topics)
        update_task(task_id, status="done", explanation=explanation_path.read_text(encoding="utf-8"))
    except Exception:
        fail(task_id)


def fail(task_id: str):
    step = load_task(task_id)["status"]
    logger.exception("Task %s failed while %s", task_id, step)
    update_task(task_id, status="failed", error=f"Something went wrong while {step}.")

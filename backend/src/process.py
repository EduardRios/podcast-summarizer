# backend/src/process.py
import uuid
from fastapi import APIRouter, BackgroundTasks, HTTPException
from .models import ProcessRequest, ProcessResponse, StatusResponse, ExplainResponse
from .utils import task_store
from pathlib import Path

from .services.download import download_audio
from .services.transcribe import transcribe_audio
from .services.clean import clean_transcript_file
from .services.extract_topics import extract_topics
from .services.explain import explain_summary
from .utils import save_task_meta, load_task_meta

router = APIRouter()

@router.post("/process", response_model=ProcessResponse)
async def start_process(req: ProcessRequest, background_tasks: BackgroundTasks):
    task_id = uuid.uuid4().hex
    task_store[task_id] = {"status": "pending"}

    background_tasks.add_task(run_pipeline, task_id, req.url)
    return {"task_id": task_id}

@router.get("/status/{task_id}", response_model=StatusResponse)
async def get_status(task_id: str):
    info = task_store.get(task_id)
    if not info:
        #metada
        meta = load_task_meta(task_id)
        if not meta:
            raise HTTPException(404, "Task not found")

        task_store[task_id] = meta
        info = meta

    return StatusResponse(
        task_id=task_id,
        status=info.get("status"),
        summary_audio_url=info.get("audio_url"),
        topics=info.get("topics")
    )

#Explain only task
@router.post("/explain/{task_id}", response_model=ExplainResponse)
async def explain_only(task_id: str, background_tasks: BackgroundTasks):
    info = task_store.get(task_id)
    if not info:
        raise HTTPException(404, "Task not found")

    task_store[task_id]["status"] = "pending_explain"
    background_tasks.add_task(run_explain_only, task_id)
    return {"task_id": task_id}

def run_explain_only(task_id: str):
    info = task_store[task_id]

    # str to path.
    cp = info.get("clean_summary_path")
    if isinstance(cp, str):
        clean_path = Path(cp)
    else:
        clean_path = cp

    # Get necessary paths
    if not clean_path or not clean_path.exists():
        rp = info.get("raw_summary_path")
        raw_path = Path(rp) if isinstance(rp, str) else rp
        clean_path = clean_transcript_file(task_id, raw_path)
        task_store[task_id]["clean_summary_path"] = str(clean_path)
        save_task_meta(task_id, task_store[task_id])

    # get topics
    topics = info.get("topics", [])
    if not topics:
        text = clean_path.read_text(encoding="utf-8")
        topics = extract_topics(text)
        task_store[task_id]["topics"] = topics
        save_task_meta(task_id, task_store[task_id])

    # Explain
    task_store[task_id]["status"] = "explaining"
    explain_path = explain_summary(task_id, clean_path, topics)

    # Save
    task_store[task_id]["explanation_url"] = f"/media/explanations/{task_id}.txt"
    task_store[task_id]["status"] = "done_explain"
    save_task_meta(task_id, task_store[task_id])

#Replace run_pipeline_stub here with:
#Downloading audio DONE
#Whisper transcription DONE
#Summarizer LLM
#text -> Audio
#etc
def run_pipeline(task_id: str, url):
    # Stage 1: Download
    task_store[task_id]["status"] = "downloading"
    audio_path = download_audio(task_id, str(url))
    save_task_meta(task_id, task_store[task_id])

    # Stage 2: Transcribe
    task_store[task_id]["status"] = "transcribing"
    transcript_path = transcribe_audio(task_id, audio_path)
    save_task_meta(task_id, task_store[task_id])

    #Stage 3: Cleaning
    task_store[task_id]["status"] = "cleaning"
    clean_path = clean_transcript_file(task_id, transcript_path)
    task_store[task_id]["clean_summary_path"] = str(clean_path)
    save_task_meta(task_id, task_store[task_id])

    #Stage 4: Topic extraction
    task_store[task_id]["status"] = "extracting topics"
    clean_text = clean_path.read_text(encoding="utf-8")
    topics = extract_topics(clean_text)
    task_store[task_id]["topics"] = topics
    save_task_meta(task_id, task_store[task_id])

    #Stage 5: Explanation
    task_store[task_id]["status"] = "explaining summary"
    expl_path = explain_summary(task_id, clean_path, topics)
    save_task_meta(task_id, task_store[task_id])

    # Stage: Done
    task_store[task_id]["status"] = "done"
    task_store[task_id]["audio_url"] = f"/media/audio/{task_id}.mp3"
    task_store[task_id]["explanation_url"] = f"/media/explanations/{task_id}.txt"
    save_task_meta(task_id, task_store[task_id])
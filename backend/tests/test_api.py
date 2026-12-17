from uuid import uuid4

import pytest
from fastapi.testclient import TestClient

from src import process
from src.app import app

client = TestClient(app)
EPISODE = {"url": "https://example.com/episode"}


@pytest.fixture(autouse=True)
def fake_steps(monkeypatch, tmp_path):
    """Replaces the slow steps, which need a network connection and large models."""

    def transcribe(task_id, audio_path):
        path = tmp_path / "raw.txt"
        path.write_text("Tests save time. Like and subscribe!", encoding="utf-8")
        return path

    def explain(task_id, clean_path, topics):
        path = tmp_path / "explanation.txt"
        path.write_text(f"{topics[0]}: {clean_path.read_text(encoding='utf-8')}", encoding="utf-8")
        return path

    monkeypatch.setattr(process, "download_audio", lambda task_id, url: tmp_path / "audio.mp3")
    monkeypatch.setattr(process, "transcribe_audio", transcribe)
    monkeypatch.setattr(process, "extract_topics", lambda text: ["Testing"])
    monkeypatch.setattr(process, "explain_summary", explain)


def start():
    return client.post("/api/v1/process", json=EPISODE).json()["task_id"]


def status(task_id):
    return client.get(f"/api/v1/status/{task_id}").json()


def test_processes_an_episode():
    task = status(start())
    assert task["status"] == "done"
    assert task["topics"] == ["Testing"]
    assert task["explanation"] == "Testing: Tests save time."
    assert task["error"] is None


def test_reports_the_step_that_failed(monkeypatch):
    def broken(task_id, audio_path):
        raise RuntimeError("private detail")

    monkeypatch.setattr(process, "transcribe_audio", broken)
    task = status(start())
    assert task["status"] == "failed"
    assert task["error"] == "Something went wrong while transcribing."


def test_fails_when_no_topics_are_found(monkeypatch):
    monkeypatch.setattr(process, "extract_topics", lambda text: [])
    assert status(start())["status"] == "failed"


def test_explains_again_without_downloading(monkeypatch):
    task_id = start()
    monkeypatch.setattr(process, "download_audio", lambda *args: pytest.fail("downloaded again"))
    monkeypatch.setattr(process, "extract_topics", lambda text: ["Quality"])
    assert client.post(f"/api/v1/explain/{task_id}").status_code == 200
    assert status(task_id)["topics"] == ["Quality"]


def test_rejects_an_invalid_address():
    assert client.post("/api/v1/process", json={"url": "--help"}).status_code == 422


def test_unknown_task():
    assert client.get(f"/api/v1/status/{uuid4()}").status_code == 404
    assert client.get("/api/v1/status/not-a-task").status_code == 422

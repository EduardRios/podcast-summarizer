from pydantic import BaseModel, HttpUrl


class ProcessRequest(BaseModel):
    url: HttpUrl


class ProcessResponse(BaseModel):
    task_id: str


class StatusResponse(BaseModel):
    task_id: str
    status: str
    topics: list[str] = []
    explanation: str | None = None
    error: str | None = None

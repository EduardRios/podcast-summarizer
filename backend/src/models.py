from pydantic import BaseModel, HttpUrl
from typing import List, Optional

class ProcessRequest(BaseModel):
    url: HttpUrl

class ProcessResponse(BaseModel):
    task_id: str

class ExplainResponse(BaseModel):
    task_id: str

class StatusResponse(BaseModel):
    task_id: str
    status: str
    summary_audio_url: Optional[str] = None
    topics: Optional[List[str]] = None
    explanation_url: Optional[str] = None
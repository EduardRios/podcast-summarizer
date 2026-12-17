# backend/src/app.py
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from .process import router as process_router
from .config import AUDIO_DIR

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
    allow_credentials=True,
)

app.include_router(process_router, prefix="/api/v1")

app.mount("/media/audio", StaticFiles(directory=AUDIO_DIR), name="audio")

@app.get("/")
def read_root():
    return {"message": "¡Hola desde app.py!"}
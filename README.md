# Podcast Summarizer

Turns a long podcast into a written explanation of its main topics, using AI models that run on your own computer.

![The app processing an episode, then showing its topics and explanation](docs/result.png)

*The screenshot uses sample data.*

**Status: in progress.** The web page, API and processing steps are connected. Next, I'm checking the quality of the explanations on full episodes.

## How it works

1. **Download** the audio with `yt-dlp`.
2. **Transcribe** it with Whisper.
3. **Clean** the transcript by removing sponsor messages, links and filler words.
4. **Find the main topics** with a local Mistral 7B model. Long episodes are shortened to evenly spaced excerpts, so they fit in the model's memory.
5. **Explain each topic**, using the most relevant parts of the transcript, found by semantic search.

The page shows each step as it happens. If one fails, it says which. An explanation can be written again without repeating the download and transcription.

## Built with

- **Backend:** Python, FastAPI, faster-whisper, Mistral 7B, Sentence Transformers
- **Frontend:** React, Vite
- **Tests:** pytest

## Run it

You need [uv](https://docs.astral.sh/uv/), Node.js and FFmpeg.

1. Download `mistral-7b-instruct-v0.2.Q4_K_M.gguf` (about 4 GB) and put it in `backend/storage/models/`.
2. Start the backend:

   ```bash
   cd backend
   uv run server.py
   ```

3. In a second terminal, start the web page:

   ```bash
   cd frontend
   npm install
   npm run dev
   ```

4. Open `http://localhost:5173`.

### Settings

Set these in `backend/.env` if you need them.

| Name | Use | Default |
|---|---|---|
| `WHISPER_MODEL` | Transcription model size | `small` |
| `WHISPER_DEVICE` | `cpu`, `cuda` or `auto` | `auto` |
| `GPU_LAYERS` | Language model layers to run on the graphics card | `0` |
| `YTDLP_COOKIES` | Path to a cookies file, for videos that need one | none |

## Tests

```bash
cd backend
uv run pytest
```

The tests cover transcript cleaning, the API and what happens when a step fails. The download and AI steps are replaced with quick stand-ins, so the tests run in seconds.

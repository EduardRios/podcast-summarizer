# Podcast Summarizer

Turns a long podcast into a written explanation of its main topics, using AI models that run on your own computer.

**Status: in progress.** The processing pipeline is written. The web page is still a prototype and plays a sample audio file instead of showing real results.

## How it works

1. **Download** the audio with `yt-dlp`.
2. **Transcribe** it with Whisper (`faster-whisper`).
3. **Clean** the transcript by removing sponsor messages, links and filler words.
4. **Find the main topics** with a local Mistral 7B model.
5. **Explain each topic**, using the most relevant parts of the transcript, found by semantic search.

Each step saves its progress, so the explanation can be run again without repeating the download and transcription.

## Built with

Python, FastAPI, faster-whisper, Mistral 7B, Sentence Transformers, React and Vite.

## Run the backend

You need Python 3.11, [uv](https://docs.astral.sh/uv/), FFmpeg and an NVIDIA graphics card with CUDA.

1. Download `mistral-7b-instruct-v0.2.Q4_K_M.gguf` and put it in `backend/storage/models/`.
2. Start the server:

   ```bash
   cd backend
   uv run server.py
   ```

3. Open `http://localhost:8000/docs` to try the API.

## Next steps

- Connect the web page to the API
- Show the topics and explanations on the page
- Report errors when a step fails
- Add tests for the transcript cleaning

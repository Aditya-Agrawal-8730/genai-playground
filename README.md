# Installation Instructions

Tested on Windows 10, Python 3.12

```powershell
py -3.12 -m venv .venv
".venv/Scripts/Activate"
pip install -r requirements.txt
```

# Running Instructions

## Backend (run first)

```powershell
uvicorn backend:app --reload --port 8000
```

## Frontend

```powershell
streamlit run frontend.py --server.headless true
```

# Repository Plan

## App Structure
- [ ] Streamlit multipage: `Chat` / `Image Generation` / `Video Generation`
- [ ] Unified FastAPI app (`APIRouter` per domain)
- [ ] Single `.env` for all providers + ComfyUI config
- [ ] Merged `requirements.txt`
- [ ] Single entry point (`run.sh` / `Makefile`) to start backend + frontend

## Chat (main surface)
- [ ] Single conversation thread: text + images inline
- [ ] Image input (upload into chat)
- [ ] Uploaded images persist in history and render on conversation reload
- [ ] Re-attach stored images into LLM context when relevant
- [ ] Provider/model selector
- [ ] Later: image generation directly in chat

## Chat Backends
- [x] OpenAI API ChatBot Support
    - [ ] Image Input Support
- [ ] Ollama (Local & RunPod) ChatBot Support
    - [ ] Configurable base URL via env var
    - [ ] Optional auth for remote (RunPod) instances
    - [ ] Image Input Support (vision-capable models only)
- [ ] GROQ ChatBot Support
    - [ ] Image Input Support (verify which Groq models accept images)
- [x] LangSmith tracing (LangChain-based providers only)

## Persistence
- [ ] SQLite schema: conversations / messages / message_images
- [ ] Local image storage (`storage/images/uploads/` + `generated/`)
- [ ] Save + load conversations with attached images
- [ ] Conversation list / new / switch / delete in sidebar
- [ ] Delete orphaned image files on conversation delete

## Image Generation (separate page)
- [ ] OpenAI Image Generation
- [ ] OpenAI Image Edit (edit current image in-place, no re-upload)
- [ ] ComfyUI Text to Image
    - [ ] Z-Image-Turbo Text to Image
    - [ ] Qwen Image 2512
- [ ] ComfyUI Image Edit
    - [ ] Qwen Image Edit 2509
- [ ] Workflow selector + seed control
- [ ] Download button on every result (bridge into main chat)
- [ ] Chain results: generated image → edit without re-upload

## Video Generation (separate page)
- [ ] ComfyUI Text to Video
    - [ ] Wan 2.2 14B Text to Video
    - [ ] LTX-2.3 Text to Video
- [ ] ComfyUI Image to Video
    - [ ] LTX-2.3 Image to Video
    - [ ] Wan 2.2 14B Image to Video
- [ ] Source image: upload or reuse last generated image
- [ ] Workflow selector + seed control
- [ ] Download button on every result

## ComfyUI Infrastructure
- [ ] ComfyUI HTTP/WebSocket client (queue, poll, fetch outputs)
- [ ] Image upload to ComfyUI input folder (`/upload/image`)
- [ ] Workflow registry (per-mode, per-workflow: path + node IDs)
- [ ] `/workflows` endpoint so frontend reads registry from backend
- [ ] Handle video output keys (`gifs` / `videos`) per workflow
- [ ] ComfyUI health check + graceful UI degradation when offline

## Docs
- [ ] README: setup, prerequisites, run instructions
- [ ] Model download table (name / type / workflow / link / install path)
- [ ] Custom node requirements per workflow
- [ ] `.env.example`
- [ ] `.gitignore` (`.env`, `storage/`, `__pycache__/`)
- [ ] Note: local dev tool, no auth, not production-ready

## Backlog
- [ ] Streaming chat responses (`.stream()` + `st.write_stream()`)
- [ ] `@traceable` on non-LangChain calls (ComfyUI, OpenAI images)
- [ ] Non-blocking ComfyUI jobs (currently blocks on WebSocket wait)
- [ ] Undo/version history for image edits
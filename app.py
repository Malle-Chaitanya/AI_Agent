"""
Shadow IT Agent — Web UI. Chat with the agent in the browser.
"""
from pathlib import Path

from dotenv import load_dotenv
from fastapi import FastAPI
from fastapi.responses import HTMLResponse, FileResponse, Response
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

load_dotenv()

from agent.command_router import route

try:
    from config import DEMO_MODE
except ImportError:
    DEMO_MODE = False

app = FastAPI(title="Shadow IT Agent", description="Chat with the AI agent for shadow app governance.")

# Mount static files (chat UI)
STATIC_DIR = Path(__file__).resolve().parent / "static"
if STATIC_DIR.exists():
    app.mount("/static", StaticFiles(directory=str(STATIC_DIR)), name="static")


class ChatRequest(BaseModel):
    message: str


class ChatResponse(BaseModel):
    reply: str
    should_exit: bool


@app.get("/api/demo-mode")
def get_demo_mode():
    """Return whether revoke is in demo mode (no production changes)."""
    return {"demo_mode": DEMO_MODE}


@app.get("/favicon.ico", include_in_schema=False)
def favicon():
    """Avoid 404 when the browser requests a tab icon."""
    return Response(status_code=204)


@app.get("/", response_class=HTMLResponse)
def index():
    """Serve the chat UI."""
    html_path = STATIC_DIR / "index.html"
    if html_path.exists():
        return FileResponse(html_path)
    return HTMLResponse(
        "<!DOCTYPE html><html><body><p>Chat UI not found. Create static/index.html.</p></body></html>"
    )


@app.post("/chat", response_model=ChatResponse)
def chat(req: ChatRequest):
    """Send a message to the agent and return the reply."""
    text = (req.message or "").strip()
    if not text:
        return ChatResponse(reply="Please type a message.", should_exit=False)
    reply, should_exit = route(text)
    return ChatResponse(reply=reply, should_exit=should_exit)

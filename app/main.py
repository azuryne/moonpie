"""
FastAPI entrypoint 

Endpoints: 
    POST /api/chat         - Stream LLM response token-by-token via SSE
    POST /api/thread       - Create new conversation thread 
    GET /api/history/{id}  - Get conversation history for a thread 
    GET /api/health        - Health check 
    GET /                  - Serves React frontend for production
"""

import json
import logging
import uuid
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, StreamingResponse
from fastapi.staticfiles import StaticFiles

from app.database import close_db, init_db
from app.graph.builder import build_graph
from app.guardrails import GuardrailError, validate_input
from app.middleware import RateLimitMiddleware
from app.schemas import ChatRequest, HistoryMessage, ThreadResponse

logging.basicConfig(level=logging.INFO)

STATIC_DIR = Path(__file__).parent.parent / "static"

@asynccontextmanager
async def lifespan(app: FastAPI):
    await init_db()
    app.state.graph = build_graph()
    yield 
    await close_db()

app = FastAPI(title="Friendly Chatbot", lifespan=lifespan)

app.add_middleware(RateLimitMiddleware)
app.add_middleware(
    CORSMiddleware, 
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# SSE streaming generator

async def stream_response(graph, message: str, thread_id: str): 
    """
    Stream LLM tokens as Server-Sent Events
    
    Uses Langgraphs's astream_events which emits granular events
    including granular tokens from the LLM (on_chat_model_stream)
    """

    config = {"configurable": {"thread_id": thread_id}}

    try: 
        async for event in graph.astream_events(
            {"messages": [{"role": "user", "content": message}]},
            config=config,
            version="v2",
        ):
            if event.get("event") == "on_chat_model_stream":
                chunk = event.get("data", {}).get("chunk")
                if chunk and hasattr(chunk, "content") and chunk.content:
                    payload = json.dumps({"token": chunk.content})
                    yield f"data: {payload}\n\n"
        yield f"data: {json.dumps({'done': True})}\n\n"

    except Exception as e: 
        yield f"data: {json.dumps({'error': str(e)})}\n\n"

# Endpoints 

@app.post("/api/chat")
async def chat(request: ChatRequest):
    """Stream LLM response token-by-token using SSE"""
    # Guardrail: validate input before hitting LLM 
    try:
        cleaned = validate_input(request.message)
    except GuardrailError as e: 
        raise HTTPException(status_code=400, detail=e.message)
    
    graph = app.state.graph
    return StreamingResponse(
        stream_response(graph, cleaned, request.thread_id),
        media_type="text/event-stream",
        headers={
            "Cache-control": "no-cache", 
            "Connection": "keep-alive",
            "X-Accel-Buffering": "no",
        },
    )

@app.post("/api/thread", response_model=ThreadResponse)
async def create_thread():
    """Create a new conversation thread"""
    return ThreadResponse(thread_id=str(uuid.uuid4()))

@app.get("/api/history/{thread_id}")
async def get_history(thread_id: str):
    """Retrieve conversation history from the latest checkpoint when user refresh the pages"""
    graph = app.state.graph
    config = {"configurable": {"thread_id": thread_id}}

    try: 
        state = await graph.aget_state(config)
        if state and state.values and "messages" in state.values:
            messages = []
            for m in state.values["messages"]: 
                if hasattr(m, "content") and m.content: 
                    messages.append(
                        HistoryMessage(
                            role="user" if m.type == "human" else "assistant",
                            content=m.content,
                        )
                    )
            return {
                "messages": messages, 
                "summary": state.values.get("summary", ""),
            }
    except Exception: 
        pass

    return {"messages": [], "summary": ""}

@app.get("/api/health")
async def health():
    return {"status": "ok"}

# Serve React 

if STATIC_DIR.exists():
    app.mount("/assets", StaticFiles(directory=STATIC_DIR / "assets"), name="assets")

    @app.get("/{full_path:path}")
    async def serve_frontend(full_path: str):
        return FileResponse(STATIC_DIR / "index.html")
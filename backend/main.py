import asyncio
import sys
import os
import time
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from graph.graph_builder import compiled_graph
from models.schemas import WebSocketEvent
from services.countries import normalize as normalize_country_name


DEFAULT_ORIGINS = ("https://meridian-intelligence-eight.vercel.app,"
                   "http://localhost:5173,http://localhost:3000,http://localhost:8000")
ALLOWED_ORIGINS = [origin.strip().rstrip("/")
                   for origin in os.getenv("ALLOWED_ORIGINS", DEFAULT_ORIGINS).split(",")
                   if origin.strip() and origin.strip() != "*"]

# Sent when an analysis has been quiet this long, so proxies keep the socket open
KEEPALIVE_SECONDS = 15.0

app = FastAPI(title="Geopolitical Risk Intelligence API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=ALLOWED_ORIGINS,
    allow_methods=["*"],
    allow_headers=["*"],
)


async def run_graph(data: dict, queue: asyncio.Queue):
    """
    Runs the LangGraph graph as a background task.
    """
    initial_state = {
        "country_a":        normalize_country_name(data.get("country_a", "Unknown")),
        "country_b":        normalize_country_name(data.get("country_b", None)),
        "gdelt_result":     None,
        "un_voting_result": None,
        "trade_result":     None,
        "sentiment_result": None,
        "final_brief":      None,
        "websocket_queue":  queue,
    }

    try:
        await compiled_graph.ainvoke(initial_state)
    except Exception as e:
        await queue.put(WebSocketEvent(
            type="error",
            message=f"Graph execution failed: {str(e)}"
        ))


@app.get("/ping")
async def ping():
    return {"ping": "pong"}


@app.get("/health")
async def health():
    return {"status": "ok"}


@app.websocket("/ws/analyze")
async def analyze(websocket: WebSocket):
    # CORS does not apply to WebSockets, so the origin is checked here. Clients
    # that are not browsers send no Origin header.
    origin = websocket.headers.get("origin")
    if origin and origin.rstrip("/") not in ALLOWED_ORIGINS:
        await websocket.close(code=1008)
        return
    await websocket.accept()
    task = None
    terminal_event_sent = False

    try:
        data = await websocket.receive_json()

        data["country_a"] = normalize_country_name(data.get("country_a"))
        data["country_b"] = normalize_country_name(data.get("country_b"))

        if not data.get("country_a"):
            await websocket.send_json({"type": "error", "message": "country_a is required"})
            return

        queue = asyncio.Queue()
        await queue.put(WebSocketEvent(
            type="agent_progress",
            agent="orchestrator",
            message="Analysis request received. Initializing agents..."
        ))

        task = asyncio.create_task(run_graph(data, queue))

        last_sent = time.monotonic()
        while True:
            try:
                event = await asyncio.wait_for(queue.get(), timeout=min(2.0, KEEPALIVE_SECONDS))
                await websocket.send_json(event.model_dump())
                last_sent = time.monotonic()
                if event.type in ("brief_complete", "error"):
                    terminal_event_sent = True
                    break
            except asyncio.TimeoutError:
                if not task.done() and time.monotonic() - last_sent >= KEEPALIVE_SECONDS:
                    await websocket.send_json({"type": "keepalive"})
                    last_sent = time.monotonic()
                if task.done():
                    if not terminal_event_sent:
                        exc = task.exception()
                        if exc:
                            await websocket.send_json({
                                "type": "error",
                                "message": f"Graph task ended without final event: {exc}"
                            })
                        else:
                            result = task.result() or {}
                            brief = result.get("final_brief") if isinstance(result, dict) else None
                            if brief is not None:
                                payload = brief.model_dump() if hasattr(brief, "model_dump") else brief
                                await websocket.send_json({
                                    "type": "brief_complete",
                                    "agent": "orchestrator",
                                    "message": "Intelligence brief generated",
                                    "payload": payload,
                                })
                            else:
                                await websocket.send_json({
                                    "type": "error",
                                    "message": "Graph task ended without final event"
                                })
                    break

    except WebSocketDisconnect:
        pass  # the finally block cancels the task, if one was started

    except Exception as e:
        try:
            await websocket.send_json({"type": "error", "message": str(e)})
        except Exception:
            pass

    finally:
        if task is not None:
            task.cancel()

# Serve compiled frontend from dist folder
frontend_dist = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "frontend", "dist")

if os.path.isdir(frontend_dist):
    app.mount("/assets", StaticFiles(directory=os.path.join(frontend_dist, "assets")), name="assets")
    app.mount("/data", StaticFiles(directory=os.path.join(frontend_dist, "data")), name="data")

    @app.get("/")
    async def serve_frontend():
        return FileResponse(os.path.join(frontend_dist, "index.html"))
    @app.get("/{path:path}")
    async def catch_all(path: str):
        file_path = os.path.join(frontend_dist, path)
        if os.path.isfile(file_path):
            return FileResponse(file_path)
        return FileResponse(os.path.join(frontend_dist, "index.html"))
else:
    print(f"Warning: Frontend build not found at {frontend_dist}")
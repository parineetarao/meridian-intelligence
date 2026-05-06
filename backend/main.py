import asyncio
import sys
import os
import re
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from contextlib import asynccontextmanager
from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from graph.graph_builder import compiled_graph
from models.schemas import WebSocketEvent


# ── Model loading at startup ───────────────────────────────────────────────────
# XLM-RoBERTa loads here — once when server starts, never again.
# Stored on app.state so all agents can access it without reloading.

@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Runs on server startup and shutdown.
    Everything before 'yield' runs at startup.
    Everything after 'yield' runs at shutdown.
    """
    print("[Startup] Loading XLM-RoBERTa sentiment model...")
    try:
        from services.sentiment_pipeline import load_sentiment_model
        app.state.sentiment_model = load_sentiment_model()
        print("[Startup] Sentiment model loaded successfully.")
    except Exception as e:
        print(f"[Startup] WARNING: Sentiment model failed to load: {e}")
        app.state.sentiment_model = None

    yield  # Server is now running and handling requests

    # Cleanup on shutdown (optional)
    print("[Shutdown] Cleaning up...")


app = FastAPI(
    title="Geopolitical Risk Intelligence API",
    lifespan=lifespan
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://localhost:3000", "*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


COUNTRY_ALIASES = {
    "US": "USA",
    "U S": "USA",
    "U.S": "USA",
    "U.S.": "USA",
    "U S A": "USA",
    "U.S.A": "USA",
    "U.S.A.": "USA",
    "UNITED STATES": "USA",
    "UNITED STATES OF AMERICA": "USA",
    "UK": "UK",
    "U K": "UK",
    "U.K": "UK",
    "U.K.": "UK",
    "UNITED KINGDOM": "UK",
    "GREAT BRITAIN": "UK",
}


def normalize_country_name(country_name: str | None) -> str | None:
    if not country_name:
        return country_name

    normalized = re.sub(r"\s+", " ", country_name.strip().upper())
    if not normalized:
        return normalized

    if normalized in COUNTRY_ALIASES:
        return COUNTRY_ALIASES[normalized]

    compact = re.sub(r"[^A-Z0-9\s]", " ", normalized)
    compact = re.sub(r"\s+", " ", compact).strip()

    return COUNTRY_ALIASES.get(compact, compact)


async def run_graph(data: dict, queue: asyncio.Queue, sentiment_model):
    """
    Runs the LangGraph graph as a background task.
    Passes the pre-loaded sentiment model through state
    so the sentiment agent doesn't reload it.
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
        "sentiment_model":  sentiment_model,
    }

    try:
        await compiled_graph.ainvoke(initial_state)
    except Exception as e:
        await queue.put(WebSocketEvent(
            type="error",
            message=f"Graph execution failed: {str(e)}"
        ))


@app.websocket("/ws/analyze")
async def analyze(websocket: WebSocket):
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

        # Pass the pre-loaded model from app.state into the graph
        sentiment_model = getattr(app.state, "sentiment_model", None)
        task = asyncio.create_task(run_graph(data, queue, sentiment_model))

        while True:
            try:
                event = await asyncio.wait_for(queue.get(), timeout=2.0)
                await websocket.send_json(event.model_dump())
                if event.type in ("brief_complete", "error"):
                    terminal_event_sent = True
                    break
            except asyncio.TimeoutError:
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
        task.cancel()

    except Exception as e:
        try:
            await websocket.send_json({"type": "error", "message": str(e)})
        except Exception:
            pass

    finally:
        try:
            task.cancel()
        except Exception:
            pass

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
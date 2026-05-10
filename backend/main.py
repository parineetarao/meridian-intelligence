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
    import asyncio
    import gdown
    import os

    csv_path = os.path.join(os.path.dirname(__file__), "data/un_voting_data.csv")
    os.makedirs(os.path.dirname(csv_path), exist_ok=True)

    if not os.path.exists(csv_path):
        print("[Startup] Downloading UN voting CSV in background...")
        async def _download():
            try:
                await asyncio.to_thread(
                    gdown.download,
                    f"https://drive.google.com/uc?id=1iyi7la_SIn5xFxYxH6wr32sX3ErlUKh8&confirm=t",
                    csv_path,
                    False
                )
                print(f"[Startup] CSV downloaded ({os.path.getsize(csv_path)/1024/1024:.0f} MB)")
            except Exception as e:
                print(f"[Startup] CSV download failed: {e}")
        asyncio.ensure_future(_download())
    else:
        print("[Startup] UN voting CSV already present")

    print("[Startup] Server ready. Sentiment model will load on first request.")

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


@app.get("/health")
async def health():
    return {"status": "ok"}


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

        task = asyncio.create_task(run_graph(data, queue))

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
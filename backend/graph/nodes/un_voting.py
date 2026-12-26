import asyncio
import json
import os
import sys
import threading
import time
from datetime import datetime
sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from models.schemas import UnVotingResult, WebSocketEvent, AgentError
from graph.state import GraphState
from services.countries import un_names

# Built from the full CSV by scripts/aggregate_un_voting.py and committed to git.
# The CSV itself is never read by the server.
_DATA_PATH = os.path.join(
    os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))),
    "data", "un_voting_aggregated.json"
)
_data = None
_load_lock = threading.Lock()

NO_VOTE = "-"


def _load_data() -> dict | None:
    """The aggregated votes, or None if the file is missing or unreadable."""
    global _data
    with _load_lock:
        if _data is None:
            try:
                with open(_DATA_PATH, encoding="utf-8") as handle:
                    data = json.load(handle)
                data["years"] = [int(d[:4]) if d else None for d in data["dates"]]
                _data = data
                print(f"[UN Voting] Loaded {len(data['dates']):,} resolutions.")
            except (OSError, ValueError, KeyError, TypeError) as e:
                print(f"[UN Voting] WARNING: Could not load {_DATA_PATH}: {e}")
        return _data


def _country_votes(data: dict, country: str) -> str | None:
    """One vote per resolution under any spelling the dataset uses."""
    lines = [data["votes"][n] for n in un_names(country) if n in data["votes"]]
    if not lines:
        return None
    if len(lines) == 1:
        return lines[0]
    return "".join(next((v for v in column if v != NO_VOTE), NO_VOTE) for column in zip(*lines))


def _shared(a: str, b: str) -> list[int]:
    """Resolutions both countries voted on."""
    return [i for i, (x, y) in enumerate(zip(a, b)) if x != NO_VOTE and y != NO_VOTE]


def _percent_same(a: str, b: str, indices: list[int]) -> float:
    return sum(a[i] == b[i] for i in indices) / len(indices) * 100


def _trend(a: str, b: str, shared: list[int], years: list) -> float | None:
    """Percentage-point change: the last 5 years against the 5 before."""
    cutoff = datetime.now().year - 5
    recent = [i for i in shared if years[i] is not None and years[i] >= cutoff]
    older = [i for i in shared if years[i] is not None and cutoff - 5 <= years[i] < cutoff]
    if not recent or not older:
        return None
    return round(_percent_same(a, b, recent) - _percent_same(a, b, older), 2)


def _topic_breakdown(data: dict, a: str, b: str, shared: list[int]) -> dict[str, float]:
    breakdown = {}
    for bit, topic in enumerate(data["topics"]):
        indices = [i for i in shared if data["topic_masks"][i] >> bit & 1]
        if len(indices) >= 5:      # only include with at least 5 shared votes
            breakdown[topic] = round(_percent_same(a, b, indices), 2)
    return breakdown


def _divergences(data: dict, a: str, b: str, shared: list[int], n: int = 5) -> list[str]:
    """Titles of the most recent resolutions the two voted differently on."""
    cutoff = datetime.now().year - 5
    titles = []
    for i in reversed(shared):     # resolutions are stored in date order
        if len(titles) == n:
            break
        title = data["titles"].get(str(i))
        if a[i] != b[i] and title and data["years"][i] >= cutoff:
            titles.append(title[:120] + "..." if len(title) > 120 else title)
    return titles


def _unavailable_result() -> UnVotingResult:
    return UnVotingResult(
        alignment_score=None,
        alignment_trend=None,
        topic_breakdown={},
        notable_divergences=[],
        years_of_data=0
    )


def _analyse(country_a: str, country_b: str | None) -> tuple[UnVotingResult, str]:
    """Returns (result, console message). Blocking: call through asyncio.to_thread."""
    data = _load_data()
    if data is None:
        return _unavailable_result(), "UN voting unavailable: the voting data file is missing."

    a = _country_votes(data, country_a)
    # Single country query — compare against USA as baseline
    b = _country_votes(data, country_b or "USA")
    shared = _shared(a, b) if a and b else []
    if not shared:
        missing = country_a if not a else (country_b if not b else "this pair")
        return _unavailable_result(), f"UN voting unavailable: no voting records for {missing}."

    alignment = round(_percent_same(a, b, shared), 2)
    trend = _trend(a, b, shared, data["years"])
    voted = [i for i, vote in enumerate(a) if vote != NO_VOTE]
    result = UnVotingResult(
        alignment_score=alignment,
        alignment_trend=trend,
        topic_breakdown=_topic_breakdown(data, a, b, shared),
        notable_divergences=_divergences(data, a, b, shared),
        years_of_data=len({data["years"][i] for i in voted} - {None}),
        data_through=max((data["dates"][i] for i in voted if data["dates"][i]), default=None),
    )
    message = (f"UN voting complete. Alignment: {alignment}% over {len(shared)} shared votes"
               + (f", 5yr trend: {trend:+.1f}pp." if trend is not None else "."))
    return result, message


# ── Main agent node ───────────────────────────────────────────────────────────

async def un_voting_node(state: GraphState) -> dict:
    """
    Agent 2 — UN Voting Alignment Tracker.
    Reads the aggregated voting file. No external API.
    """
    agent_name = "un_voting"
    queue = state.get("websocket_queue")
    start_time = time.time()

    try:
        country_a = state["country_a"]
        country_b = state.get("country_b")

        if queue:
            await queue.put(WebSocketEvent(
                type="agent_started",
                agent=agent_name,
                message=f"Analysing UN voting records for {country_a}..."
            ))

        result, message = await asyncio.to_thread(_analyse, country_a, country_b)

        if queue:
            await queue.put(WebSocketEvent(
                type="agent_complete",
                agent=agent_name,
                message=message,
                payload=result.model_dump(),
                elapsed_seconds=round(time.time() - start_time, 1),
            ))

        return {"un_voting_result": result}

    except Exception as e:
        error = AgentError(agent_name=agent_name, error_message=str(e))
        if queue:
            await queue.put(WebSocketEvent(
                type="agent_error",
                agent=agent_name,
                message=f"UN voting failed: {str(e)}"
            ))
        return {"un_voting_result": error}

import asyncio
import sys
import os
import re
sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

import pandas as pd
from models.schemas import UnVotingResult, WebSocketEvent, AgentError
from graph.state import GraphState

# ── Load CSV once at import time ──────────────────────────────────────────────
# This runs when the server starts, not on every request.
# 947k rows loaded into memory once — all queries are instant after this.
_DATA_PATH = os.path.join(
    os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))),
    "data", "un_voting_data.csv"
)
_df = None


# ── Helper functions ──────────────────────────────────────────────────────────

COUNTRY_NAME_MAP = {
    # USA variants
    "USA":            "UNITED STATES",
    "US":             "UNITED STATES",
    "UNITED STATES":  "UNITED STATES",
    "AMERICA":        "UNITED STATES",
    "UNITED STATES OF AMERICA": "UNITED STATES",
    "US":                 "UNITED STATES OF AMERICA",
    "AMERICA":            "UNITED STATES OF AMERICA",
    "UNITED STATES":      "UNITED STATES OF AMERICA",

    # UK variants
    "UK":             "UNITED KINGDOM",
    "BRITAIN":        "UNITED KINGDOM",
    "GREAT BRITAIN":  "UNITED KINGDOM",
    "UNITED KINGDOM": "UNITED KINGDOM",
    "ENGLAND":        "UNITED KINGDOM",

    # Russia
    "RUSSIA":             "RUSSIAN FEDERATION",

    # Korea
    "SOUTH KOREA":        "REPUBLIC OF KOREA",
    "NORTH KOREA":        "DEMOCRATIC PEOPLE'S REPUBLIC OF KOREA",

    # Iran
    "IRAN":               "ISLAMIC REPUBLIC OF IRAN",

    # Syria
    "SYRIA":              "SYRIAN ARAB REPUBLIC",

    # Bolivia
    "BOLIVIA":            "PLURINATIONAL STATE OF BOLIVIA",

    # Venezuela
    "VENEZUELA":          "BOLIVARIAN REPUBLIC OF VENEZUELA",

    # Tanzania
    "TANZANIA":           "UNITED REPUBLIC OF TANZANIA",

    # Vietnam
    "VIETNAM":            "VIET NAM",

    # Laos
    "LAOS":               "LAO PEOPLE'S DEMOCRATIC REPUBLIC",

    # Moldova
    "MOLDOVA":            "REPUBLIC OF MOLDOVA",

    # Congo
    "CONGO":              "DEMOCRATIC REPUBLIC OF THE CONGO",
    "DRC":                "DEMOCRATIC REPUBLIC OF THE CONGO",

    # Libya
    "LIBYA":              "STATE OF LIBYA",

    # Palestine
    "PALESTINE":          "PALESTINE",

    # Taiwan - not a UN member
    "TAIWAN":             None,

    # Kosovo - not universally recognised
    "KOSOVO":             None,

    # Czechia
    "CZECH REPUBLIC":     "CZECHIA",
    "CZECHIA":            "CZECHIA",

    # UAE
    "UAE":                "UNITED ARAB EMIRATES",

    # Gambia
    "GAMBIA":             "GAMBIA (THE)",

    # Bahamas
    "BAHAMAS":            "BAHAMAS (THE)",

    # Central African Republic
    "CAR":                "CENTRAL AFRICAN REPUBLIC",

    # Ivory Coast
    "IVORY COAST":        "COTE D'IVOIRE",

    # Timor Leste
    "EAST TIMOR":         "TIMOR-LESTE",

    # Eswatini
    "SWAZILAND":          "ESWATINI",

    # North Macedonia
    "MACEDONIA":          "NORTH MACEDONIA",

    # Cape Verde
    "CAPE VERDE":         "CABO VERDE",
}


def _clean_country_input(country_name: str) -> str:
    cleaned = re.sub(r"[^A-Z0-9\s]", " ", country_name.upper()).strip()
    cleaned = re.sub(r"\s+", " ", cleaned)
    return cleaned


def _country_candidates(country_name: str) -> list[str]:
    cleaned = _clean_country_input(country_name)
    candidates = [cleaned]

    alias = COUNTRY_NAME_MAP.get(cleaned)
    if alias:
        candidates.append(alias)

    collapsed = cleaned.replace(" ", "")
    if collapsed in COUNTRY_NAME_MAP:
        candidates.append(COUNTRY_NAME_MAP[collapsed])

    unique = []
    for candidate in candidates:
        if candidate and candidate not in unique:
            unique.append(candidate)
    return unique

def _load_df():
    global _df
    if _df is not None:
        return _df
    try:
        _df = pd.read_csv(_DATA_PATH, low_memory=False)
        _df["ms_name"] = _df["ms_name"].str.strip().str.upper()
        _df["ms_vote"] = _df["ms_vote"].str.strip().str.upper()
        _df["date"] = pd.to_datetime(_df["date"], errors="coerce")
        _df["year"] = _df["date"].dt.year
        print(f"[UN Voting] Loaded {len(_df):,} voting records.")
    except Exception as e:
        print(f"[UN Voting] WARNING: Could not load CSV: {e}")
        _df = None
    return _df

def _get_country_votes(country_name: str) -> pd.DataFrame:
    _load_df()

    name = country_name.strip().upper()

    # Check alias map first
    mapped = COUNTRY_NAME_MAP.get(name)
    if mapped is None and name in COUNTRY_NAME_MAP:
        # Country exists in map but maps to None (not UN member)
        print(f"[UN Voting] {name} is not a UN member state")
        return pd.DataFrame()
    if mapped:
        name = mapped

    # Try exact match
    exact = _df[_df["ms_name"] == name]
    if len(exact) > 0:
        return exact

    # Case insensitive fallback
    ci_match = _df[_df["ms_name"].str.upper() == name.upper()]
    if len(ci_match) > 0:
        return ci_match

    # Contains match
    partial = _df[_df["ms_name"].str.contains(
        name, case=False, na=False, regex=False
    )]
    if len(partial) > 0:
        return partial

    # Try word-by-word match for long names
    words = [w for w in name.split() if len(w) > 3]
    for word in words:
        match = _df[_df["ms_name"].str.contains(word, na=False, regex=False)]
        if len(match) > 0 and len(match) < 500:
            return match

    return pd.DataFrame()


def _compute_alignment(df_a: pd.DataFrame, df_b: pd.DataFrame) -> tuple[float, int]:
    """
    Computes what percentage of shared votes the two countries
    cast the same way (both Y, both N, or both A).

    Returns (alignment_score 0-100, number of shared votes).
    """
    # Merge on resolution ID — only keep resolutions both countries voted on
    merged = pd.merge(
        df_a[["undl_id", "ms_vote"]].rename(columns={"ms_vote": "vote_a"}),
        df_b[["undl_id", "ms_vote"]].rename(columns={"ms_vote": "vote_b"}),
        on="undl_id"
    )

    if len(merged) == 0:
        return 0.0, 0

    # Count votes where both countries voted the same way
    same = (merged["vote_a"] == merged["vote_b"]).sum()
    alignment = (same / len(merged)) * 100
    return round(float(alignment), 2), len(merged)


def _compute_trend(df_a: pd.DataFrame, df_b: pd.DataFrame) -> float:
    """
    Computes alignment trend over the last 5 years.
    Returns percentage point change: negative = falling alignment.
    """
    current_year = pd.Timestamp.now().year
    cutoff = current_year - 5

    recent = pd.merge(
        df_a[df_a["year"] >= cutoff][["undl_id", "ms_vote"]].rename(columns={"ms_vote": "vote_a"}),
        df_b[df_b["year"] >= cutoff][["undl_id", "ms_vote"]].rename(columns={"ms_vote": "vote_b"}),
        on="undl_id"
    )

    older = pd.merge(
        df_a[(df_a["year"] >= cutoff - 5) & (df_a["year"] < cutoff)][["undl_id", "ms_vote"]].rename(columns={"ms_vote": "vote_a"}),
        df_b[(df_b["year"] >= cutoff - 5) & (df_b["year"] < cutoff)][["undl_id", "ms_vote"]].rename(columns={"ms_vote": "vote_b"}),
        on="undl_id"
    )

    if len(recent) == 0 or len(older) == 0:
        return 0.0

    recent_alignment = (recent["vote_a"] == recent["vote_b"]).sum() / len(recent) * 100
    older_alignment  = (older["vote_a"]  == older["vote_b"]).sum()  / len(older)  * 100

    return round(float(recent_alignment - older_alignment), 2)


def _compute_topic_breakdown(df_a: pd.DataFrame, df_b: pd.DataFrame) -> dict[str, float]:
    """
    Computes alignment score broken down by subject topic.
    Maps raw subject strings to 5 clean categories.
    """
    topic_keywords = {
        "human_rights":   ["HUMAN RIGHTS", "HUMANITARIAN", "WOMEN", "CHILD", "TORTURE"],
        "security":       ["SECURITY", "DISARMAMENT", "NUCLEAR", "WEAPON", "PEACEKEEPING", "TERRORISM"],
        "economic":       ["ECONOMIC", "TRADE", "DEVELOPMENT", "FINANCE", "POVERTY"],
        "decolonisation": ["COLONIAL", "SELF-DETERMINATION", "TERRITORY", "OCCUPATION"],
        "legal":          ["LEGAL", "LAW", "COURT", "TREATY", "CONVENTION"],
    }

    breakdown = {}

    for topic, keywords in topic_keywords.items():
        # Filter to resolutions whose subject contains any keyword
        pattern = "|".join(keywords)
        mask_a = df_a["subjects"].str.upper().str.contains(pattern, na=False)
        mask_b = df_b["subjects"].str.upper().str.contains(pattern, na=False)

        topic_a = df_a[mask_a]
        topic_b = df_b[mask_b]

        if len(topic_a) == 0 or len(topic_b) == 0:
            continue

        score, count = _compute_alignment(topic_a, topic_b)
        if count >= 5:  # Only include if at least 5 shared votes
            breakdown[topic] = score

    return breakdown


def _get_notable_divergences(df_a: pd.DataFrame, df_b: pd.DataFrame, n: int = 5) -> list[str]:
    """
    Finds recent high-profile resolutions where the two countries
    voted differently. Returns the resolution titles.
    """
    current_year = pd.Timestamp.now().year

    merged = pd.merge(
        df_a[["undl_id", "ms_vote", "date", "title"]].rename(
            columns={"ms_vote": "vote_a", "date": "date_a", "title": "title_a"}),
        df_b[["undl_id", "ms_vote"]].rename(columns={"ms_vote": "vote_b"}),
        on="undl_id"
    )

    # Only divergent votes in the last 5 years
    merged["date_a"] = pd.to_datetime(merged["date_a"], errors="coerce")
    recent = merged[merged["date_a"].dt.year >= current_year - 5]
    divergent = recent[recent["vote_a"] != recent["vote_b"]]

    if len(divergent) == 0:
        return []

    # Return titles of most recent divergences
    divergent = divergent.sort_values("date_a", ascending=False)
    titles = divergent["title_a"].dropna().head(n).tolist()

    # Truncate long titles
    return [t[:120] + "..." if len(str(t)) > 120 else str(t) for t in titles]


def _neutral_result() -> UnVotingResult:
    return UnVotingResult(
        alignment_score=50.0,
        alignment_trend=0.0,
        topic_breakdown={},
        notable_divergences=[],
        years_of_data=0
    )


# ── Main agent node ───────────────────────────────────────────────────────────

async def un_voting_node(state: GraphState) -> dict:
    """
    Agent 2 — UN Voting Alignment Tracker.
    Queries the local CSV using pandas.
    No external API — all computation is local.
    """
    agent_name = "un_voting"
    queue = state.get("websocket_queue")

    try:
        import asyncio as _asyncio
        for _attempt in range(10):
            if _load_df() is not None:
                break
            print(f"[UN Voting] CSV not ready yet, waiting... ({_attempt+1}/10)")
            await _asyncio.sleep(3)

        if _df is None:
            raise RuntimeError("UN voting CSV not available.")

        country_a = state["country_a"]
        country_b = state.get("country_b")

        if queue:
            await queue.put(WebSocketEvent(
                type="agent_started",
                agent=agent_name,
                message=f"Analysing UN voting records for {country_a}..."
            ))

        # Yield control so other agents can start simultaneously
        await asyncio.sleep(0)

        # Get all votes for each country
        df_a = _get_country_votes(country_a)

        if len(df_a) == 0:
            result = _neutral_result()
            if queue:
                await queue.put(WebSocketEvent(
                    type="agent_complete",
                    agent=agent_name,
                    message=(
                        f"UN voting unavailable for {country_a} (no UN voting records). "
                        "Using neutral defaults."
                    ),
                    payload=result.model_dump(),
                    elapsed_seconds=0.0
                ))
            return {"un_voting_result": result}

        if country_b:
            df_b = _get_country_votes(country_b)
            if len(df_b) == 0:
                result = _neutral_result()
                if queue:
                    await queue.put(WebSocketEvent(
                        type="agent_complete",
                        agent=agent_name,
                        message=(
                            f"UN voting unavailable for {country_b} (no UN voting records). "
                            "Using neutral defaults."
                        ),
                        payload=result.model_dump(),
                        elapsed_seconds=0.0
                    ))
                return {"un_voting_result": result}
        else:
            # Single country query — compare against USA as baseline
            df_b = _get_country_votes("UNITED STATES OF AMERICA")

        # Run all computations
        alignment_score, total_votes = _compute_alignment(df_a, df_b)
        alignment_trend              = _compute_trend(df_a, df_b)
        topic_breakdown              = _compute_topic_breakdown(df_a, df_b)
        notable_divergences          = _get_notable_divergences(df_a, df_b)

        # Year range
        years_of_data = int(df_a["year"].nunique())

        result = UnVotingResult(
            alignment_score=alignment_score,
            alignment_trend=alignment_trend,
            topic_breakdown=topic_breakdown,
            notable_divergences=notable_divergences,
            years_of_data=years_of_data
        )

        if queue:
            await queue.put(WebSocketEvent(
                type="agent_complete",
                agent=agent_name,
                message=(f"UN voting complete. Alignment: {alignment_score}%, "
                         f"5yr trend: {alignment_trend:+.1f}pp over {total_votes} shared votes."),
                payload=result.model_dump(),
                elapsed_seconds=0.0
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
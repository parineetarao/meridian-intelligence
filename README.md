# MERIDIAN: Geopolitical Risk Intelligence

![Python](https://img.shields.io/badge/Python-3.11-blue?style=flat-square)
![FastAPI](https://img.shields.io/badge/FastAPI-009688?style=flat-square)
![LangGraph](https://img.shields.io/badge/LangGraph-multi--agent-orange?style=flat-square)
![React](https://img.shields.io/badge/React-18-61DAFB?style=flat-square)

Pick two countries on a 3D globe. Four agents query public data sources in parallel, and MERIDIAN returns a brief on the state of the relationship: a stability score, flashpoints, trade leverage, voting alignment, media sentiment and a 90-day escalation estimate.

Every sentence in the brief is built from retrieved data by fixed templates. **No language model writes any part of it.**

**[Live app](https://meridian-intelligence-eight.vercel.app/)** · **[Video walkthrough](https://www.loom.com/share/453b4ad131c04c938a9b0df5ff0d9afa)** · **[API health](https://meridian-intelligence-1.onrender.com/health)**

> The backend runs on a free tier and sleeps after 15 minutes of inactivity. The first request after that takes about a minute.

---

## Contents

- [Architecture](#architecture)
- [How an analysis runs](#how-an-analysis-runs)
- [The four agents](#the-four-agents)
- [Scoring](#scoring)
- [When data is missing](#when-data-is-missing)
- [Tech stack](#tech-stack)
- [Run it locally](#run-it-locally)
- [Deployment](#deployment)
- [Limitations](#limitations)

---

## Architecture

```mermaid
flowchart LR
    subgraph Browser["Browser (Vercel)"]
        Globe["3D globe<br/>pick two countries"]
        Panels["Live agent trace<br/>and brief"]
    end

    subgraph API["FastAPI backend (Render)"]
        WS["WebSocket /ws/analyze"]
        subgraph Graph["LangGraph"]
            G["Conflict agent"]
            U["UN voting agent"]
            T["Trade agent"]
            S["Sentiment agent"]
            O["Orchestrator<br/>score and brief"]
        end
    end

    Globe -->|country pair| WS
    WS --> G & U & T & S
    G & U & T & S --> O
    O --> WS
    WS -->|events| Panels

    G <--> GDELT[("GDELT DOC 2.0")]
    U <--> UN[("UN votes<br/>committed JSON")]
    T <--> CT[("UN Comtrade")]
    S <--> NEWS[("NewsAPI")]
    S <--> HF[("Hugging Face<br/>Inference API")]
```

The four agents start together (fan-out) and the orchestrator runs once all of them have finished (fan-in). An agent that fails returns an error object, so the other three still produce a brief.

## How an analysis runs

```mermaid
sequenceDiagram
    actor User
    participant UI as React app
    participant API as FastAPI
    participant Agents as Four agents
    participant Orch as Orchestrator

    User->>UI: Select two countries
    UI->>API: Open WebSocket, send pair
    API->>API: Check origin, normalise names
    API->>Agents: Start in parallel
    loop While agents work
        Agents-->>UI: started, progress, complete or error
        API-->>UI: keepalive after 15s of silence
    end
    Agents->>Orch: Four results or errors
    Orch->>Orch: Score, then fill templates
    Orch-->>UI: brief_complete
```

## The four agents

| Agent | Source | What it produces |
|---|---|---|
| **Conflict** | GDELT DOC 2.0, English articles naming both countries close together | Intensity score (0-100) from headline keywords, trend, linked conflict and cooperation headlines |
| **UN voting** | 5,694 General Assembly resolutions, up to December 2025 | Alignment percentage, breakdown by topic, five-year trend, recent divergences |
| **Trade** | UN Comtrade annual flows | Volume, balance, dependency asymmetry, leverage holder, main sectors, supply-chain risk |
| **Sentiment** | NewsAPI (last 30 days, English) scored by `cardiffnlp/twitter-xlm-roberta-base-sentiment` | Overall and per-domain tone (economic, military, diplomatic), recent shift |

Only headlines that concern **both** countries are counted. The conflict agent needs at least 5 such articles before it reports a score, and sentiment from fewer than 10 is marked low confidence.

## Scoring

```mermaid
flowchart TD
    A["Agent results"] --> B{"At least two<br/>dimensions with data?"}
    B -- No --> C["INSUFFICIENT DATA<br/>no score"]
    B -- Yes --> D["Weighted concern,<br/>weights renormalised"]
    D --> E["Score = 100 - concern"]
    E --> F{"Listed pair?"}
    F -- Known rivals --> G["Apply upper cap"]
    F -- Known allies --> H["Apply lower floor"]
    F -- Neither --> I["Keep computed score"]
    G & H & I --> J{"Final score"}
    J -- "65 or more" --> K["COOPERATIVE"]
    J -- "42 to under 65" --> L["TENSE"]
    J -- "under 42" --> M["HOSTILE"]
```

| Dimension | Weight | Concern value (0-100) |
|---|---|---|
| Conflict intensity | 0.35 | GDELT intensity score |
| Alignment decline | 0.25 | Five-year voting trend: +20 points is 0, -20 points is 100 |
| Trade dependency | 0.25 | Size of the dependency asymmetry |
| Negative sentiment | 0.15 | Overall tone, inverted |

The weights and the pair limits are judgement calls made for this project, not a validated model. When a limit changes the score, the brief also shows the unadjusted one.

The **90-day escalation estimate** is rule-based: it starts from the score, rises if sentiment or voting alignment is falling sharply, and is capped by the type of relationship.

## When data is missing

A missing value is reported as unavailable and is never replaced with zero.

```mermaid
flowchart TD
    subgraph Conflict["Conflict data"]
        C1{"Cached under 24h?"} -- Yes --> C2["Use cache"]
        C1 -- No --> C3["Query GDELT<br/>25s limit"]
        C3 -- Success --> C4["Live"]
        C3 -- Refused --> C5{"Cache under 30 days?"}
        C5 -- Yes --> C6["Use it, labelled stale"]
        C5 -- No --> C7["Unavailable"]
    end

    subgraph Sentiment["Sentiment"]
        S1["Call model API<br/>with retries"] -- Success --> S2["Model score"]
        S1 -- "No token, error or timeout" --> S3["Keyword estimate,<br/>labelled in the brief"]
    end

    subgraph Trade["Trade"]
        T1["Query Comtrade<br/>one request at a time"] -- Data --> T2["Live"]
        T1 -- "No data" --> T3{"Stored estimate<br/>for this pair?"}
        T3 -- Yes --> T4["Labelled estimated"]
        T3 -- No --> T5["Unavailable"]
    end
```

Flashpoints are each tied to one headline (with its link) or to one hand-written background line, which is shown as background context.

## Tech stack

| Layer | Technology |
|---|---|
| Agent orchestration | LangGraph |
| Backend | FastAPI, uvicorn, Pydantic, pandas, httpx |
| Streaming | WebSocket with an `asyncio.Queue` |
| Sentiment model | XLM-RoBERTa through the Hugging Face Inference API |
| Frontend | React 18, Vite, Tailwind CSS |
| 3D globe | Three.js, React Three Fiber |
| Hosting | Render (backend), Vercel (frontend) |

No model runs on the server. A local measurement of two analyses at once peaked at 128 MB of memory, within the free tier's 512 MB.

## Run it locally

You need Python 3.11, Node.js 18 or later and a [NewsAPI](https://newsapi.org) key. A [Hugging Face](https://huggingface.co/settings/tokens) token with Inference Providers access is optional.

**Backend**

```bash
python -m venv venv
venv\Scripts\activate          # Windows
source venv/bin/activate       # macOS or Linux
pip install -r backend/requirements.txt
cd backend
uvicorn main:app --reload --port 8000
```

`backend/.env`:

```
NEWSAPI_KEY=your_key
HF_TOKEN=your_token
```

**Frontend**, in a second terminal:

```bash
cd frontend
npm install
npm run dev
```

`frontend/.env`:

```
VITE_WS_URL=ws://127.0.0.1:8000/ws/analyze
```

Open `http://localhost:5173`.

**Tests**

```bash
cd backend
pip install -r requirements-dev.txt
python -m pytest tests -q
```

**UN voting data** is committed as `backend/data/un_voting_aggregated.json`. To rebuild it, put the voting CSV from the [UN Digital Library](https://digitallibrary.un.org/record/3939716) in `backend/data/` and run `python scripts/aggregate_un_voting.py`.

## Deployment

**Backend (Render):** create a Blueprint from this repository; `render.yaml` defines the service. Set `NEWSAPI_KEY` and `HF_TOKEN` in the dashboard. If your frontend has a different address, update `ALLOWED_ORIGINS`.

**Frontend (Vercel):** set the root directory to `frontend`, add `VITE_WS_URL=wss://<your-render-url>/ws/analyze` and redeploy.

## Project structure

```
backend/
├── main.py                  FastAPI app and WebSocket
├── graph/
│   ├── graph_builder.py     LangGraph topology
│   ├── nodes/               Four agents and the orchestrator
│   ├── narrative.py         Facts derived from agent data
│   └── brief.py             Sentence templates and flashpoints
├── services/                API clients, country names, keywords
├── models/schemas.py        Result and event types
├── data/                    Aggregated UN votes, country baselines
└── tests/
frontend/src/                React app: globe, agent trace, brief
scripts/                     UN data aggregation
render.yaml                  Render service definition
```

## Limitations

| Limitation | Effect |
|---|---|
| GDELT rate limiting | Conflict data is often stale or unavailable |
| NewsAPI free tier (100 requests a day) | Limits how many analyses can run |
| English-language news only | Misses local-language coverage |
| Keyword-based conflict scoring | Can misread a headline's meaning |
| Comtrade reporting gaps | Some pairs have no trade data |
| Static UN voting file | Votes after December 2025 are not included |

Analyses that tend to show the features well: India and China, USA and Israel, Russia and Ukraine, France and Germany.

---

## Author

**Parineeta Rao**, BTech in AI and Data Science (3rd year)
[GitHub](https://github.com/parineetarao) · [LinkedIn](https://www.linkedin.com/in/parineeta-rao-14097a355/)

*MERIDIAN is a portfolio project. Its scores and estimates are for demonstration and are not geopolitical advice.*

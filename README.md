# MERIDIAN
### Geopolitical Risk Intelligence System

A production-grade multi-agent AI platform that analyses bilateral relationships between any two countries using four specialised agents querying live global 
databases in parallel — producing a structured intelligence brief with stability scoring, threat assessment, and 90-day escalation outlook.

**[Video Walkthrough](https://www.loom.com/share/453b4ad131c04c938a9b0df5ff0d9afa)** · **[Frontend](https://meridian-intelligence-eight.vercel.app/)** *(backend deployment in progress — run locally for full functionality)*

---

## What It Does

MERIDIAN answers one question: **how stable or risky is the bilateral relationship between two countries right now?**

Select any two countries on the interactive 3D globe. Four AI agents fire in parallel — querying conflict event streams, diplomatic voting records, bilateral trade flows, and multilingual news sentiment. An orchestrator synthesises the results into a composite stability score and a structured intelligence brief, streamed to the browser in real time over WebSocket.

---

## Architecture
User selects country pair on 3D globe

│

▼

┌─────────────────────────────────────┐

│         LangGraph Graph             │

│  Fan-out → 4 parallel agents        │

│                                     │

│  ┌───────────┐  ┌───────────────┐  │

│  │   GDELT   │  │  UN Voting    │  │

│  │ Monitor   │  │  Tracker      │  │

│  └─────┬─────┘  └──────┬────────┘  │

│  ┌─────┴─────┐  ┌──────┴────────┐  │

│  │   Trade   │  │  Sentiment    │  │

│  │ Analyser  │  │  Analyser     │  │

│  └─────┬─────┘  └──────┬────────┘  │

│        └───────┬────────┘           │

│          ┌─────▼──────┐             │

│          │Orchestrator│             │

│          └────────────┘             │

└─────────────────────────────────────┘

│

▼

Intelligence brief streamed

via WebSocket to browser

### Agent 1 — GDELT Conflict Monitor
- Queries GDELT DOC 2.0 — a global news event stream updating every 15 minutes
- Computes event intensity score (0–100) from keyword analysis across 250 articles
- Classifies articles as conflict / neutral / cooperative via tone scoring
- Surfaces top signal articles with clickable source links

### Agent 2 — UN Voting Alignment Tracker
- Queries 947,434 UN General Assembly voting records from 1946–2025
- Computes bilateral alignment score across all shared votes
- Breaks down alignment by topic: human rights, security, economic, decolonisation, legal
- Computes 5-year trend and recent notable divergences

### Agent 3 — Economic Dependency Analyser
- Queries UN Comtrade API for bilateral trade flows
- Computes dependency asymmetry score and identifies the leverage holder
- Identifies critical sectors and classifies supply chain risk

### Agent 4 — Diplomatic Sentiment Analyser
- Fetches 100 articles via NewsAPI
- Runs XLM-RoBERTa multilingual sentiment model across 100 languages
- Computes sentiment by domain: economic, military, diplomatic
- Tracks sentiment velocity (7-day vs 30-day baseline)

### Orchestrator
- Fires when all 4 agents complete (LangGraph fan-in)
- Computes composite stability score using a weighted formula
- Calls Groq (Llama 3.1 8B) to synthesise a structured intelligence brief
- Streams all events to browser in real time via WebSocket + asyncio.Queue

---

## Stability Score Formula
score = 100 − (

0.35 × conflict_intensity +

0.25 × alignment_decline  +

0.25 × trade_dependency   +

0.15 × negative_sentiment

)

Weights reference the Political Instability Task Force (PITF) methodology.

| Score | Classification |
|-------|---------------|
| ≥ 65 | COOPERATIVE |
| 42–64 | TENSE |
| < 42 | HOSTILE |

Corrections applied for 50+ known country pairs where raw data would produce geopolitically incorrect scores.

---

## Tech Stack

| Layer | Technology |
|-------|-----------|
| Agent framework | LangGraph (fan-out / fan-in graph) |
| Backend | FastAPI + uvicorn |
| Real-time streaming | WebSocket + asyncio.Queue |
| NLP model | XLM-RoBERTa (cardiffnlp, 100 languages) |
| LLM synthesis | Groq API — Llama 3.1 8B Instant |
| 3D globe | Three.js + React Three Fiber |
| Frontend | React 18 + Vite 5 + Tailwind CSS |
| Data processing | pandas, httpx |

---

## Data Sources

| Source | Data | Frequency |
|--------|------|-----------|
| GDELT DOC 2.0 | Global news event stream | Every 15 minutes |
| UN Comtrade | Bilateral trade flows | Annual |
| UN Dag Hammarskjöld Library | 947K voting records (1946–2025) | Static |
| NewsAPI | News articles for sentiment | Real-time |

---

## Features

- **Real-time agent streaming** — watch four agents run in parallel with live console output
- **Interactive 3D globe** — photorealistic Three.js Earth with glowing country nodes and relationship arcs
- **Tiered node visibility** — 30 major nations always visible, 40 medium powers fade in on zoom
- **Expandable intelligence cards** — drill into raw agent data per metric dimension
- **CAMEO signal analysis** — conflict / cooperative / neutral article ratio from tone scoring
- **Key signal sources** — clickable article links that drive each score
- **Data confidence badge** — shows which agents returned data (X/4 sources) per brief
- **Known context injection** — geopolitical background for 20+ major pairs prevents LLM hallucination

---

## Local Development

### Prerequisites
- Python 3.11
- Node.js 18+
- API keys: NewsAPI, Groq

### Backend

```bash
cd backend
python -m venv venv
venv\Scripts\activate       # Windows
source venv/bin/activate    # Mac/Linux
pip install -r requirements.txt
```

Create `backend/.env`:
NEWSAPI_KEY=your_key_here

GROQ_API_KEY=your_key_here

Place `un_voting_data.csv` in `backend/data/` — source: [UN Dag Hammarskjöld Library](https://digitallibrary.un.org/record/3939716)

```bash
uvicorn main:app --port 8000
```

### Frontend

```bash
cd frontend
npm install
npm run dev
```

Open `http://localhost:5173`

---

## Best Demo Pairs

| Pair | Why it works well |
|------|------------------|
| India — China | All 4 agents return data, LAC border context, strong signals |
| USA — Israel | Military aid context, Gaza coverage, high GDELT intensity |
| Russia — Ukraine | Active conflict, strongly negative sentiment across all domains |
| Saudi Arabia — Iran | Proxy war context, correctly zero trade, divergent UN voting |
| France — Germany | Cooperative baseline, tests allied pair framing |
| India — Pakistan | Nuclear rivalry, Kashmir context, high escalation signals |

---

## Known Limitations

| Limitation | Impact |
|-----------|--------|
| GDELT rate limiting | Uses 15-minute TTL cache to reduce repeat requests |
| Comtrade 12-month data lag | Falls back to prior year automatically |
| Comtrade coverage gaps for some pairs | Known trade volume fallbacks for major pairs |
| UN CSV size (347MB) | Pre-aggregated to 14.8MB JSON for deployment |
| NewsAPI free tier (100 req/day) | Sufficient for demo traffic |

Data confidence is shown per brief (1–4 sources). Analysis completes even when individual agents fail.

---

## Project Structure
meridian-intelligence/

├── backend/

│   ├── main.py                     # FastAPI app, WebSocket, lifespan handler

│   ├── requirements.txt

│   ├── graph/

│   │   ├── graph_builder.py        # LangGraph topology

│   │   ├── state.py                # TypedDict GraphState

│   │   └── nodes/

│   │       ├── gdelt_monitor.py    # Agent 1 — Conflict

│   │       ├── un_voting.py        # Agent 2 — Diplomacy

│   │       ├── trade_analyser.py   # Agent 3 — Economics

│   │       ├── sentiment_agent.py  # Agent 4 — Sentiment

│   │       └── orchestrator.py     # Scoring + LLM synthesis

│   ├── services/

│   │   ├── gdelt_client.py

│   │   ├── comtrade_client.py

│   │   ├── news_client.py

│   │   ├── sentiment_pipeline.py

│   │   └── llm_client.py

│   └── data/

│       ├── country_baselines.json

│       ├── un_voting_part1.json

│       └── un_voting_part2.json

└── frontend/

├── src/

│   ├── App.jsx

│   ├── components/

│   │   ├── Globe.jsx

│   │   ├── AgentTracePanel.jsx

│   │   └── RiskBriefViewer.jsx

│   └── hooks/

│       └── useWebSocket.js

└── package.json

---

## Interview Notes

**Why asyncio.Queue between WebSocket and LangGraph?**
LangGraph runs as a background task. The WebSocket handler cannot await the graph directly — the queue decouples the graph execution lifecycle from the HTTP connection, allowing events to stream as each agent completes rather than waiting for the full graph.

**Why XLM-RoBERTa loads at startup?**
Loading 1.1GB at request time adds 30–45 seconds to every analysis. Loading once at startup via FastAPI's lifespan handler amortises the cost across all requests.

**Why Union[AgentResult, AgentError] instead of Optional?**
Optional implies absence. Union makes the failure case explicit — the orchestrator must handle both types, preventing silent failures from propagating to the intelligence brief.

**Why 0.35 / 0.25 / 0.25 / 0.15 weights?**
Conflict intensity has highest weight as active military events are the strongest short-term destabiliser. Trade dependency and diplomatic alignment carry equal weight as structural factors. Sentiment has the lowest weight as the noisiest signal.

---

## Author

**Parineeta Rao** — Final Year BTech, AI & Data Science

---

*MERIDIAN is a project demonstrating multi-agent system design, real-time data pipelines, and geopolitical risk modelling. All analysis is for demonstration purposes only and does not constitute geopolitical advice.*

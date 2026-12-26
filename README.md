# MERIDIAN — Geopolitical Risk Intelligence System

![MERIDIAN](https://img.shields.io/badge/MERIDIAN-Geopolitical%20Intelligence-00d4aa?style=for-the-badge)
![Python](https://img.shields.io/badge/Python-3.11-blue?style=for-the-badge)
![React](https://img.shields.io/badge/React-18-61DAFB?style=for-the-badge)
![LangGraph](https://img.shields.io/badge/LangGraph-Multi--Agent-orange?style=for-the-badge)

A production-grade multi-agent geopolitical risk intelligence platform. Select any two countries on an interactive 3D globe and four specialised AI agents run in parallel — querying live global databases — to produce a structured intelligence brief in real time.

---

## Live Demo
**[Video Walkthrough](https://www.loom.com/share/453b4ad131c04c938a9b0df5ff0d9afa)** · **[Frontend](https://meridian-intelligence-eight.vercel.app/)** 
**Backend:** [Hugging Face Spaces](https://meridian-intelligence.onrender.com)

---

## What It Does

MERIDIAN answers one question: **how stable or risky is the bilateral relationship between two countries right now?**

Instead of showing raw data, it synthesises four independent data sources through a multi-agent pipeline and produces a structured intelligence brief — including a composite stability score, threat assessment, economic leverage analysis, and 90-day escalation outlook.

---

## Architecture

### Multi-Agent Pipeline

Four specialised agents run in **parallel** via LangGraph fan-out topology:
User Query
│
▼
┌─────────────────────────────────────────┐
│           LangGraph Graph               │
│  ┌──────────┐  ┌──────────┐            │
│  │  GDELT   │  │UN Voting │            │
│  │ Monitor  │  │ Tracker  │            │
│  └────┬─────┘  └────┬─────┘            │
│  ┌────┴─────┐  ┌────┴─────┐            │
│  │  Trade   │  │Sentiment │            │
│  │ Analyser │  │ Analyser │            │
│  └────┬─────┘  └────┬─────┘            │
│       └──────┬───────┘                 │
│         ┌────▼─────┐                   │
│         │Orchestrat│                   │
│         │   or     │                   │
│         └──────────┘                   │
└─────────────────────────────────────────┘
│
▼
Intelligence Brief (WebSocket stream)

### Agent 1 — GDELT Conflict Monitor
- Queries GDELT DOC 2.0 API — updates every 15 minutes
- Fetches up to 250 articles mentioning both countries
- Computes event intensity score (0-100) from keyword analysis
- Classifies articles as conflict/neutral/cooperative via tone scoring
- Surfaces top conflict and cooperative signal articles with URLs

### Agent 2 — UN Voting Alignment Tracker
- Queries 947,434 UN General Assembly voting records (1946-2025)
- Computes bilateral alignment score across all shared votes
- Breaks down alignment by topic: human rights, security, economic, decolonisation, legal
- Computes 5-year trend and notable recent divergences

### Agent 3 — Economic Dependency Analyser
- Queries UN Comtrade API for bilateral trade flows
- Computes dependency asymmetry score
- Identifies critical sectors and leverage holder
- Classifies supply chain risk (HIGH/MEDIUM/LOW)

### Agent 4 — Diplomatic Sentiment Analyser
- Fetches 100 articles via NewsAPI
- Scores sentiment with XLM-RoBERTa through the Hugging Face Inference API (keyword lexicon if unavailable)
- Computes sentiment by domain: economic, military, diplomatic
- Tracks sentiment velocity (7-day vs 30-day baseline)

### Orchestrator
- Fires when all 4 agents complete
- Computes composite stability score:
score = 100 - (0.35×conflict + 0.25×alignment_decline +
0.25×dependency + 0.15×neg_sentiment)
- Applies geopolitical corrections for known hostile/friendly pairs
- Builds the brief from the agent data with fixed templates (no language model)
- Streams results via WebSocket

---

## Tech Stack

### Backend
| Component | Technology |
|-----------|-----------|
| Framework | FastAPI + uvicorn |
| Agent Graph | LangGraph (fan-out/fan-in) |
| Streaming | WebSocket + asyncio.Queue |
| NLP Model | XLM-RoBERTa (cardiffnlp), via Hugging Face Inference API |
| Data | pandas, httpx |

### Frontend
| Component | Technology |
|-----------|-----------|
| Framework | React 18 + Vite 5 |
| 3D Globe | Three.js + React Three Fiber |
| Styling | Tailwind CSS |
| Font | Space Grotesk |

### Data Sources
| Source | Data | Update Frequency |
|--------|------|-----------------|
| GDELT DOC 2.0 | Global news event stream | Every 15 minutes |
| UN Comtrade | Bilateral trade flows | Annual |
| UN Dag Library | 947K voting records (1946-2025) | Static |
| NewsAPI | News articles for sentiment | Real-time |

---

## Stability Score Formula
stability = 100 - (
0.35 × conflict_intensity +
0.25 × alignment_decline +
0.25 × trade_dependency +
0.15 × negative_sentiment
)

Weights reference the Political Instability Task Force (PITF) methodology. Score thresholds:
- **≥ 65**: COOPERATIVE
- **42-64**: TENSE
- **< 42**: HOSTILE

Corrections applied for 50+ known country pairs where data limitations would produce geopolitically incorrect scores.

---

## Key Features

- **Real-time WebSocket streaming** — agent progress streams to browser as it happens
- **Interactive 3D globe** — Three.js photorealistic Earth with glowing country nodes
- **Tiered node visibility** — 30 Tier 1 nations always visible, 40 Tier 2 fade in on zoom
- **Relationship arcs** — clicking a country shows partner/rival network arcs
- **Expandable intelligence cards** — drill down into raw agent data per metric
- **CAMEO signal analysis** — conflict/cooperative/neutral ratio from article tone
- **Key signal sources** — clickable article links driving the score
- **Data confidence badge** — shows which agents provided data (X/4 sources)
- **Known context injection** — 20+ major pairs have geopolitical background provided to LLM

---

## Local Development

### Prerequisites
- Python 3.11
- Node.js 18+
- An API key for NewsAPI

### Backend Setup

```bash
cd backend
python -m venv venv
venv\Scripts\activate  # Windows
pip install -r requirements.txt
```

Create `backend/.env`:
NEWSAPI_KEY=your_newsapi_key
HF_TOKEN=your_hugging_face_token

UN voting data is committed as `backend/data/un_voting_aggregated.json`. To rebuild it,
put the CSV from the UN Dag Hammarskjöld Library in `backend/data/` and run
`python scripts/aggregate_un_voting.py`.

Run backend:
```bash
uvicorn main:app --port 8000
```

### Frontend Setup

```bash
cd frontend
npm install
npm run dev
```

Visit `http://localhost:5173`

---

## Deployment

- **Backend (Render):** `render.yaml` defines the service. Set `NEWSAPI_KEY` and `HF_TOKEN` in the dashboard.
- **Frontend (Vercel):** set `VITE_WS_URL=wss://<render-url>/ws/analyze` and redeploy.

---

## Data Limitations

| Limitation | Impact | Mitigation |
|-----------|--------|-----------|
| GDELT rate limiting | 0 articles returned | 24h cache, stale fallback |
| Comtrade 12-month lag | No 2025 data | Fallback to 2024/2023 |
| Comtrade coverage gaps | Some pairs return $0 | Known trade volume fallbacks |
| Hugging Face API unavailable | Sentiment is a keyword estimate | Labelled as such in the brief |
| Render free tier sleeps | First request after 15 idle minutes is slow | None |

**Data confidence** is displayed per brief (1-4 sources). High confidence requires all 4 agents to return data.

---

## Best Demo Pairs

These pairs produce the most accurate and complete analysis:

| Pair | Why |
|------|-----|
| India — China | All 4 agents work, high coverage, LAC context |
| USA — Israel | All 4 agents work, Gaza context, military aid |
| Russia — Ukraine | Active conflict, strong signals across all agents |
| Saudi Arabia — Iran | Proxy war context, correct zero trade |
| France — Germany | Cooperative baseline, tests ally framing |
| India — Pakistan | Nuclear rivalry, Kashmir context |

---

## Project Structure
meridian-intelligence/
├── backend/
│   ├── main.py                    # FastAPI app, WebSocket
│   ├── requirements.txt
│   ├── graph/
│   │   ├── graph_builder.py       # LangGraph topology
│   │   ├── state.py               # TypedDict GraphState
│   │   └── nodes/
│   │       ├── gdelt_monitor.py   # Agent 1
│   │       ├── un_voting.py       # Agent 2
│   │       ├── trade_analyser.py  # Agent 3
│   │       ├── sentiment_agent.py # Agent 4
│   │       └── orchestrator.py    # Scoring + brief assembly
│   ├── services/
│   │   ├── gdelt_client.py
│   │   ├── comtrade_client.py
│   │   ├── news_client.py
│   │   ├── sentiment_pipeline.py
│   │   └── known_contexts.py
│   ├── models/
│   │   └── schemas.py
│   └── data/
│       ├── country_baselines.json
│       └── un_voting_aggregated.json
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

## Author

**Parineeta Rao**  
3rd Year BTech — AI & Data Science  
[GitHub](https://github.com/parineetarao) · [LinkedIn](https://www.linkedin.com/in/parineeta-rao-14097a355/)

---

*MERIDIAN is a portfolio project demonstrating multi-agent AI system design, real-time data pipelines, and geopolitical risk modelling. All analysis is for demonstration purposes only.*
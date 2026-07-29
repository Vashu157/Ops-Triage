# Ops Triage Copilot 🤖⚡

> **A multi-agent, MCP-powered operations triage system** — ingests business requests (support tickets, internal ops, Slack messages), routes them through specialized **LangGraph** agents, retrieves context via **ChromaDB RAG**, executes real actions via a **custom MCP ticketing server**, and escalates to a human when confidence is low.

---

## 🏛️ Architecture Overview

```
                 Incoming Request (API / Slack / Email / Dashboard)
                                         │
                                         ▼
                                ┌─────────────────┐
                                │  Router Agent   │  ── classifies intent: billing | technical | ops | unknown
                                └────────┬────────┘     sets confidence score (0.0 to 1.0)
                                         │
                                    ┌────┴────┐
                                    │         │
                                    ▼         ▼
                              ┌────────┐ ┌────────────┐
                              │  RAG   │ │   Action   │  ← calls custom MCP tools (create/update/close tickets)
                              │ Agent  │ │   Agent    │
                              └───┬────┘ └─────┬──────┘
                                  │             │
                                  └──────┬──────┘
                                         ▼
                                ┌─────────────────┐
                                │ Escalation Agent│  ── flags for human if confidence < 0.65
                                └────────┬────────┘
                                         ▼
                                ┌──────────────────┐
                                │ Supervisor Agent │  ── aggregates trace, logs DB audit, emits final response
                                └──────────────────┘
```

---

## 🛠️ Tech Stack

| Layer | Technology |
|---|---|
| **Orchestration** | LangGraph (5-node state machine with conditional routing) |
| **LLM Provider** | Groq + Llama 3.3 (with offline rule-based fallback) |
| **Tool Protocol** | Custom Python MCP Server (FastMCP stdio transport) |
| **Vector DB** | ChromaDB (local persisted collection) |
| **Embeddings** | `sentence-transformers/all-MiniLM-L6-v2` |
| **Backend API** | FastAPI + SQLAlchemy |
| **Database** | SQLite (`ops_triage.db` with WAL mode) |
| **Frontend UI** | React + Vite (modern dark dashboard with live agent trace timeline) |
| **Deployment** | Render Blueprint (`render.yaml`) |

---

## 📁 Repository Structure

```
ops-triage-copilot/
├── backend/                    # FastAPI application
│   ├── main.py                 # App entrypoint, middleware, routers
│   ├── database.py             # SQLAlchemy models (tickets, audit_log, agent_decisions, incoming_requests)
│   ├── models.py               # Pydantic schemas + TriageState TypedDict
│   ├── seed_data.py            # 30 mock requests/tickets generator
│   └── routers/
│       ├── requests.py         # POST /ingest (triggers LangGraph), GET /requests, GET /trace
│       └── tickets.py          # Full REST CRUD + full-text search
├── mcp-server/                 # Custom MCP Ticketing Server (Differentiator)
│   ├── server.py               # FastMCP server with 7 exposed tools
│   ├── ticketing_db.py         # Standalone SQLite data layer
│   ├── test_mcp_tools.py       # 31-assertion test suite
│   └── claude_desktop_config.json # Claude Desktop integration config
├── agents/                     # LangGraph Agent Nodes
│   ├── graph.py                # StateGraph wiring & conditional edge logic
│   ├── router_agent.py         # Intent classification & confidence scoring
│   ├── rag_agent.py            # RAG synthesis agent
│   ├── action_agent.py         # Action agent calling MCP ticketing tools
│   ├── escalation_agent.py     # Human escalation agent (<0.65 threshold)
│   └── supervisor_agent.py     # Response synthesizer & DB persistence
├── rag/                        # Vector RAG Pipeline
│   ├── ingest.py               # Chunking & ChromaDB vector embedding script
│   ├── retriever.py            # RAGRetriever module (chunks, scores, citations)
│   └── knowledge_base/         # 25 Markdown docs (policies, runbooks, FAQs, SLAs)
├── frontend/                   # React Dashboard (Vite)
│   └── src/
│       ├── App.jsx             # Main dashboard with live polling
│       ├── index.css           # Glassmorphic dark design system
│       ├── api.js              # FastAPI REST client
│       └── components/
│           ├── MetricsBar.jsx  # KPI metrics cards
│           ├── RequestList.jsx # Inbox panel with category badges & filters
│           ├── AgentTrace.jsx  # Step-by-step agent execution timeline
│           └── SubmitRequest.jsx # Live request ingestion form
├── render.yaml                 # Render deployment blueprint
├── DEMO_SCRIPT.md              # 3-minute video presentation script
├── requirements.txt            # Python dependencies
├── .env.example                # Environment variable template
└── README.md
```

---

## ⚡ Quick Start

### 1. Clone & Setup Environment

```bash
git clone <your-repo-url>
cd ops-triage-copilot

# Create virtual environment
python -m venv venv
venv\Scripts\activate        # Windows
# source venv/bin/activate   # Mac/Linux

pip install -r requirements.txt
```

### 2. Set Up Environment Variables

```bash
copy .env.example .env
```
*(Optionally add `GROQ_API_KEY` from [console.groq.com](https://console.groq.com/). System automatically falls back gracefully if not set).*

### 3. Seed Database & Ingest Knowledge Base

```bash
# Seed mock tickets & requests
python -m backend.seed_data

# Embed 25 KB documents into ChromaDB
python -m rag.ingest --reset
```

### 4. Run the Backend API

```bash
uvicorn backend.main:app --reload --port 8000
```
- Interactive Swagger UI: **http://localhost:8000/docs**

### 5. Run the React Dashboard

In a new terminal:
```bash
cd frontend
npm install
npm run dev
```
- Open Dashboard: **http://localhost:5173**

---

## 🧪 Testing

### Test 1: Full Multi-Agent State Machine (CLI)
```bash
python -m agents.graph
```

### Test 2: MCP Ticketing Server (31 Assertions)
```bash
python mcp-server/test_mcp_tools.py
```

### Test 3: RAG Vector Retriever
```bash
python -m rag.retriever "I was charged twice"
```

---

## 🔌 Connecting Custom MCP Server to Claude Desktop

Merge `mcp-server/claude_desktop_config.json` into your `%APPDATA%\Claude\claude_desktop_config.json`:

```json
{
  "mcpServers": {
    "ops-triage-ticketing": {
      "command": "python",
      "args": ["mcp-server/server.py"],
      "cwd": "C:\\path\\to\\ops-triage-copilot",
      "env": {
        "DATABASE_PATH": "C:\\path\\to\\ops-triage-copilot\\ops_triage.db"
      }
    }
  }
}
```

---

## 🚀 Deployment (Render)

This repository includes a `render.yaml` blueprint:
1. Connect this repo to Render (render.com).
2. Render will automatically detect `render.yaml` and deploy:
   - **FastAPI Web Service**: `ops-triage-backend`
   - **React Static Site**: `ops-triage-dashboard`
3. Add your `GROQ_API_KEY` in the Render dashboard environment settings.

---

## 📜 License

MIT License

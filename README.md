# Ops Triage Copilot

> **Multi-agent triage system** — ingests business requests (support tickets, internal ops, Slack messages), routes them through specialized LangGraph agents, retrieves context via RAG, takes real actions via MCP tools, and escalates to a human when confidence is low.

---

## Architecture

```
Incoming Request (API / Dashboard)
         │
         ▼
  ┌─────────────┐
  │ Router Agent│  ── classifies intent: billing | technical | ops | unknown
  └──────┬──────┘
         │
    ┌────┴────┐
    │         │
    ▼         ▼
┌────────┐ ┌────────────┐
│  RAG   │ │   Action   │  ← calls MCP tools (create/update/close tickets)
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
  │ Supervisor Agent │  ── aggregates, logs outcome, returns final response
  └──────────────────┘
```

## Tech Stack

| Layer | Technology |
|---|---|
| Orchestration | LangGraph |
| LLM | Groq + Llama 3.3 (free tier) |
| Tool layer | Custom MCP Server (ticketing) |
| Vector DB | ChromaDB (local) |
| Embeddings | `sentence-transformers` (local, free) |
| Backend | FastAPI |
| Database | SQLite |
| Frontend | React (Vite) |
| Deployment | Render (free tier) |

---

## Project Structure

```
ops-triage-copilot/
├── backend/                    # FastAPI application
│   ├── main.py                 # App entrypoint, middleware, routers
│   ├── database.py             # SQLAlchemy models + DB engine
│   ├── models.py               # Pydantic schemas
│   ├── seed_data.py            # Mock data generator
│   └── routers/
│       ├── requests.py         # POST /ingest, GET /requests
│       └── tickets.py          # Ticket CRUD + search
├── mcp-server/                 # Custom MCP ticketing server (Phase 2)
│   ├── server.py
│   ├── ticketing_db.py
│   └── tools.py
├── agents/                     # LangGraph agent nodes (Phase 4)
│   ├── graph.py                # StateGraph wiring
│   ├── router_agent.py
│   ├── rag_agent.py
│   ├── action_agent.py
│   ├── escalation_agent.py
│   └── supervisor_agent.py
├── rag/                        # RAG pipeline (Phase 3)
│   ├── ingest.py
│   ├── retriever.py
│   └── knowledge_base/         # 25 markdown policy/runbook docs
├── frontend/                   # React dashboard (Phase 5)
│   └── src/
│       ├── App.jsx
│       └── components/
├── chroma_db/                  # ChromaDB persisted index (auto-created)
├── ops_triage.db               # SQLite database (auto-created)
├── requirements.txt
├── .env.example
└── README.md
```

---

## Quick Start

### 1. Clone & Setup

```bash
git clone <your-repo-url>
cd ops-triage-copilot

# Create virtual environment
python -m venv venv
venv\Scripts\activate        # Windows
# source venv/bin/activate   # Mac/Linux

pip install -r requirements.txt
```

### 2. Configure Environment

```bash
copy .env.example .env
# Edit .env and add your GROQ_API_KEY
```

Get a free Groq API key at [console.groq.com](https://console.groq.com/).

### 3. Seed Mock Data

```bash
python -m backend.seed_data
```

### 4. Run the API

```bash
uvicorn backend.main:app --reload --port 8000
```

Visit **http://localhost:8000/docs** for the interactive Swagger UI.

### 5. Run the Frontend (Phase 5)

```bash
cd frontend
npm install
npm run dev
```

Visit **http://localhost:5173**

---

## API Endpoints

| Method | Path | Description |
|---|---|---|
| `POST` | `/api/requests/ingest` | Ingest a new request |
| `GET` | `/api/requests` | List all requests |
| `GET` | `/api/requests/{id}` | Get single request |
| `GET` | `/api/requests/{id}/trace` | Get full agent trace |
| `POST` | `/api/tickets` | Create a ticket |
| `GET` | `/api/tickets` | List tickets (filterable) |
| `GET` | `/api/tickets/search?q=...` | Full-text ticket search |
| `GET` | `/api/tickets/{id}` | Get single ticket |
| `PATCH` | `/api/tickets/{id}` | Update ticket |
| `POST` | `/api/tickets/{id}/close` | Close ticket with resolution |
| `GET` | `/health` | Health check |

---

## Build Phases

| Phase | Status | Description |
|---|---|---|
| **Phase 1** | ✅ Complete | FastAPI skeleton, SQLite schema, mock data |
| **Phase 2** | 🔜 Next | Custom MCP ticketing server |
| **Phase 3** | 🔜 | RAG pipeline + ChromaDB |
| **Phase 4** | 🔜 | LangGraph 5-node state machine |
| **Phase 5** | 🔜 | React dashboard |
| **Phase 6** | 🔜 | Deploy to Render |

---

## Integration Test Cases

| Input | Expected Route | Expected Output |
|---|---|---|
| "I was charged twice" | router→rag→action | Billing ticket created, refund policy cited |
| "API returning 503 errors" | router→rag→action | Critical ticket + runbook cited |
| "How do I request PTO?" | router→rag→action | Policy retrieved, email drafted |
| "xyzzy foobar" | router→escalation | Escalated, confidence too low |

---

## License

MIT

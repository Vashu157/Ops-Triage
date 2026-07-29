# Ops Triage Copilot — 3-Minute Video Demo Script

> **Target Audience**: Technical Recruiters, Engineering Managers, AI/LLM System Interviewers.
> **Total Duration**: ~3 minutes.

---

## 🎬 Act 1: The Pitch & Architecture (0:00 – 0:45)

**[Visual: Screen shows the React Dashboard running at http://localhost:5173 with top KPIs]**

**Speaker**:
> "Hi! Today I'm demoing **Ops Triage Copilot** — an enterprise-grade multi-agent workflow system built with **LangGraph**, a custom **MCP ticketing server**, **ChromaDB RAG**, and **FastAPI**.
>
> In modern operations, support tickets and Slack requests are either manually triaged by humans, or handled by basic LLM wrappers that lack context and tool access.
>
> Ops Triage Copilot solves this by orchestrating a 5-node agent state machine:
> 1. A **Router Agent** classifies incoming intent (billing, technical, ops, or unknown) and assigns a confidence score.
> 2. A **RAG Agent** retrieves context and cites exact internal runbooks and company policy docs from vector storage.
> 3. An **Action Agent** calls real tools via an MCP server to create and assign work tickets in SQLite.
> 4. An **Escalation Agent** automatically flags low-confidence or ambiguous requests for human review.
> 5. A **Supervisor Agent** aggregates the trace, writes audit logs, and formats the final response."

---

## ⚙️ Act 2: Custom MCP Server Differentiator (0:45 – 1:30)

**[Visual: Show `mcp-server/server.py` and run `python mcp-server/test_mcp_tools.py` in terminal]**

**Speaker**:
> "What sets this project apart is the **custom Model Context Protocol (MCP) server** I built from scratch in Python.
>
> The MCP server wraps our SQLite database with 7 standard tools: `create_ticket`, `get_ticket`, `update_ticket`, `close_ticket`, `list_tickets`, `search_tickets`, and `get_ticket_stats`.
>
> It runs via stdio transport and can be connected directly to **Claude Desktop** or invoked natively by our LangGraph agents at runtime. I've also built a 31-test assertion suite verifying its CRUD and full-text search capabilities."

---

## 🚀 Act 3: Live Demo — 3 Test Cases (1:30 – 2:30)

**[Visual: Switch to React Dashboard -> Submit Request Form]**

### Demo Case 1: Billing Duplicate Charge
**Action**: Click *"Billing Duplicate"* chip and hit **Ingest & Route**.
**Speaker**:
> "Let's submit a billing inquiry: *'I was charged twice for the Pro plan ($99) on July 1st.'*
> Watch the live Agent Trace timeline update. The Router classifies this as `billing` with **95% confidence**. The RAG agent retrieves `refund_policy.md` and `invoice_faq.md`. The Action Agent invokes our MCP tool to create Ticket #38. The full loop runs end-to-end in 1.2 seconds."

### Demo Case 2: Technical Outage / 503 Error
**Action**: Click *"Technical 503"* chip and hit **Ingest & Route**.
**Speaker**:
> "Now a critical tech request: *'Our API integration returned 503 error at 14:00 UTC.'*
> The Router classifies it as `technical` (95% confidence), RAG pulls `outage_procedure.md` and `tech_escalation_runbook.md`, and the Action Agent creates a **critical priority** ticket assigned to `technical-team`."

### Demo Case 3: Ambiguous / Gibberish Request (Escalation)
**Action**: Click *"Gibberish / Unknown"* chip and hit **Ingest & Route**.
**Speaker**:
> "Finally, what happens when input is ambiguous or low signal?
> Input: *'asdkjhasd qwerty nonononono fix please'*.
> The Router yields a confidence score of **0.30** — which is below our 0.65 threshold. The LangGraph conditional edge immediately routes to the **Escalation Agent**. Instead of taking unsafe actions, the system flags it for human review and notifies the operator."

---

## 📊 Act 4: Metrics, Audit Trail & Wrap-up (2:30 – 3:00)

**[Visual: Show Top Metrics Bar and MCP Tickets Tab]**

**Speaker**:
> "The dashboard gives operators full visibility with real-time KPI metrics, an audit trail of every agent decision, and direct access to the SQLite ticket database.
>
> The system is fully containerized and deployable to **Render** via `render.yaml`.
> Thank you for watching! Check out the code and complete documentation in the GitHub repo below."

---

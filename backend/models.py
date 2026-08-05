"""
models.py — Pydantic v2 schemas for API request/response validation.

Schema families:
  - IncomingRequest   (Create / Read)
  - Ticket            (Create / Update / Read)
  - AgentDecision     (Create / Read)
  - AuditLog          (Create / Read)
  - TriageState       (LangGraph state — TypedDict, used by agents)
  - TriageResponse    (Final response returned to caller)
"""

from __future__ import annotations

from datetime import datetime
from typing import Any, Optional
from typing_extensions import TypedDict

from pydantic import BaseModel, Field


# ---------------------------------------------------------------------------
# Enums (plain string constants — avoids import issues with Python enums in JSON)
# ---------------------------------------------------------------------------
CATEGORIES = {"billing", "technical", "ops", "unknown"}
PRIORITIES = {"low", "medium", "high", "critical"}
TICKET_STATUSES = {"open", "in_progress", "escalated", "resolved", "closed"}
REQUEST_STATUSES = {"pending", "processing", "processed", "failed"}
SOURCES = {"api", "slack", "email", "manual"}
AGENTS = {"router", "rag", "action", "escalation", "supervisor"}


# ===========================================================================
# IncomingRequest schemas
# ===========================================================================

class IncomingRequestCreate(BaseModel):
    """Payload accepted by POST /api/requests/ingest."""

    raw_input: str = Field(..., min_length=3, description="The raw text of the incoming request")
    source: str = Field(default="api", description="Origin: api | slack | email | manual")

    model_config = {"json_schema_extra": {
        "example": {
            "raw_input": "I was charged twice this month for the Pro plan. Please help!",
            "source": "email",
        }
    }}


class IncomingRequestRead(BaseModel):
    """Full record returned by GET /api/requests/{id}."""

    id: int
    raw_input: str
    source: str
    status: str
    ticket_id: Optional[int] = None
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


class IncomingRequestList(BaseModel):
    """Paginated list response for GET /api/requests."""

    total: int
    items: list[IncomingRequestRead]


# ===========================================================================
# Ticket schemas
# ===========================================================================

class TicketCreate(BaseModel):
    """Used by the Action Agent (via MCP) to create a ticket."""

    title: str = Field(..., min_length=5)
    description: str = Field(..., min_length=10)
    category: str = Field(default="unknown")
    priority: str = Field(default="medium")
    assignee: Optional[str] = None
    tags: Optional[str] = None

    model_config = {"json_schema_extra": {
        "example": {
            "title": "Double charge on Pro plan",
            "description": "Customer reports duplicate billing for July. Account ID: ACC-4821.",
            "category": "billing",
            "priority": "high",
            "assignee": "billing-team",
            "tags": "billing,duplicate-charge,urgent",
        }
    }}


class TicketUpdate(BaseModel):
    """Partial update — all fields optional."""

    title: Optional[str] = None
    description: Optional[str] = None
    status: Optional[str] = None
    priority: Optional[str] = None
    resolution: Optional[str] = None
    assignee: Optional[str] = None
    tags: Optional[str] = None


class TicketRead(BaseModel):
    """Full ticket record."""

    id: int
    title: str
    description: str
    category: str
    priority: str
    status: str
    resolution: Optional[str] = None
    assignee: Optional[str] = None
    tags: Optional[str] = None
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


class TicketList(BaseModel):
    total: int
    items: list[TicketRead]


# ===========================================================================
# AgentDecision schemas
# ===========================================================================

class AgentDecisionCreate(BaseModel):
    request_id: int
    agent_name: str
    decision: Optional[str] = None
    confidence: Optional[float] = Field(default=None, ge=0.0, le=1.0)
    retrieved_docs: Optional[list[str]] = None   # list of source citations
    tool_calls: Optional[list[dict[str, Any]]] = None
    escalated: bool = False
    duration_ms: Optional[int] = None


class AgentDecisionRead(BaseModel):
    id: int
    request_id: int
    agent_name: str
    decision: Optional[str] = None
    confidence: Optional[float] = None
    retrieved_docs: Optional[str] = None
    tool_calls: Optional[str] = None
    escalated: bool
    duration_ms: Optional[int] = None
    created_at: datetime

    model_config = {"from_attributes": True}


# ===========================================================================
# AuditLog schemas
# ===========================================================================

class AuditLogCreate(BaseModel):
    request_id: int
    event_type: str
    details: Optional[dict[str, Any]] = None
    actor: Optional[str] = "system"


class AuditLogRead(BaseModel):
    id: int
    request_id: int
    event_type: str
    details: Optional[str] = None
    actor: Optional[str] = None
    created_at: datetime

    model_config = {"from_attributes": True}


# ===========================================================================
# LangGraph state — shared across all agent nodes
# ===========================================================================

class TriageState(TypedDict, total=False):
    """Shared state passed through all LangGraph nodes."""

    request_id: int
    raw_input: str
    source: str

    # Router output
    category: str               # billing | technical | ops | unknown
    confidence: float           # 0.0 – 1.0
    router_reasoning: str

    # RAG output
    retrieved_docs: list[str]   # list of chunk texts
    doc_sources: list[str]      # source filenames / doc IDs
    rag_summary: str            # the LLM-generated RAG answer block

    # Action output
    action_taken: str
    tool_calls: list[dict]      # MCP tool call records
    ticket_id: Optional[int]

    # Escalation output
    escalated: bool
    escalation_reason: str

    # Supervisor / final
    final_response: str
    audit_trail: list[dict]     # per-agent log entries for dashboard


# ===========================================================================
# Final triage response (returned from POST /ingest after full agent loop)
# ===========================================================================

class TriageResponse(BaseModel):
    """Response returned to the caller after the agent loop completes."""

    request_id: int
    category: str
    confidence: float
    escalated: bool
    ticket_id: Optional[int] = None
    final_response: str
    audit_trail: list[dict] = Field(default_factory=list)

    model_config = {"json_schema_extra": {
        "example": {
            "request_id": 42,
            "category": "billing",
            "confidence": 0.91,
            "escalated": False,
            "ticket_id": 17,
            "final_response": "A billing ticket has been created (ID: 17). Our team will review the duplicate charge within 24 hours.",
            "audit_trail": [
                {"agent": "router", "decision": "billing", "confidence": 0.91},
                {"agent": "rag", "docs_retrieved": 3},
                {"agent": "action", "tool": "create_ticket", "ticket_id": 17},
                {"agent": "supervisor", "outcome": "resolved"},
            ],
        }
    }}

"""
database.py — SQLAlchemy ORM models and SQLite engine setup.

Tables:
  - incoming_requests  : raw inbound messages (tickets/emails/Slack)
  - tickets            : created/managed work items
  - agent_decisions    : per-agent log (router, rag, action, escalation, supervisor)
  - audit_log          : immutable event log for the full triage lifecycle
"""

import os
from datetime import datetime

from sqlalchemy import (
    Boolean,
    Column,
    DateTime,
    Float,
    ForeignKey,
    Integer,
    String,
    Text,
    create_engine,
)
from sqlalchemy.orm import DeclarativeBase, Session, relationship

# ---------------------------------------------------------------------------
# Engine
# ---------------------------------------------------------------------------
DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./ops_triage.db")

connect_args = {}
if DATABASE_URL.startswith("sqlite"):
    connect_args["check_same_thread"] = False

engine = create_engine(
    DATABASE_URL,
    connect_args=connect_args,
    echo=False,
)


# ---------------------------------------------------------------------------
# Base
# ---------------------------------------------------------------------------
class Base(DeclarativeBase):
    pass


# ---------------------------------------------------------------------------
# Tables
# ---------------------------------------------------------------------------

class IncomingRequest(Base):
    """Raw inbound message before any agent processing."""

    __tablename__ = "incoming_requests"

    id = Column(Integer, primary_key=True, index=True)
    raw_input = Column(Text, nullable=False)
    source = Column(String(50), default="api")          # api | slack | email | manual
    status = Column(String(30), default="pending")      # pending | processing | processed | failed
    ticket_id = Column(Integer, ForeignKey("tickets.id"), nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # relationships
    ticket = relationship("Ticket", back_populates="request", uselist=False)
    agent_decisions = relationship("AgentDecision", back_populates="request")
    audit_entries = relationship("AuditLog", back_populates="request")


class Ticket(Base):
    """Work item created (or updated) by the Action Agent via MCP tools."""

    __tablename__ = "tickets"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(255), nullable=False)
    description = Column(Text, nullable=False)
    category = Column(String(50), nullable=False)       # billing | technical | ops | unknown
    priority = Column(String(20), default="medium")     # low | medium | high | critical
    status = Column(String(30), default="open")         # open | in_progress | escalated | resolved | closed
    resolution = Column(Text, nullable=True)
    assignee = Column(String(100), nullable=True)
    tags = Column(String(255), nullable=True)           # comma-separated
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # relationships
    request = relationship("IncomingRequest", back_populates="ticket", uselist=False)


class AgentDecision(Base):
    """Per-agent decision log — one row per agent that ran on a request."""

    __tablename__ = "agent_decisions"

    id = Column(Integer, primary_key=True, index=True)
    request_id = Column(Integer, ForeignKey("incoming_requests.id"), nullable=False)
    agent_name = Column(String(50), nullable=False)      # router | rag | action | escalation | supervisor
    decision = Column(Text, nullable=True)               # human-readable decision text
    confidence = Column(Float, nullable=True)            # 0.0 – 1.0
    retrieved_docs = Column(Text, nullable=True)         # JSON array of source citations
    tool_calls = Column(Text, nullable=True)             # JSON array of MCP tool calls made
    escalated = Column(Boolean, default=False)
    duration_ms = Column(Integer, nullable=True)         # agent wall-clock time
    created_at = Column(DateTime, default=datetime.utcnow)

    # relationships
    request = relationship("IncomingRequest", back_populates="agent_decisions")


class AuditLog(Base):
    """Immutable append-only event log for every state transition."""

    __tablename__ = "audit_log"

    id = Column(Integer, primary_key=True, index=True)
    request_id = Column(Integer, ForeignKey("incoming_requests.id"), nullable=False)
    event_type = Column(String(80), nullable=False)      # e.g. REQUEST_INGESTED, AGENT_STARTED, TICKET_CREATED
    details = Column(Text, nullable=True)                # JSON blob with arbitrary context
    actor = Column(String(80), nullable=True)            # agent name or "system" or "human"
    created_at = Column(DateTime, default=datetime.utcnow)

    # relationships
    request = relationship("IncomingRequest", back_populates="audit_entries")


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def create_tables():
    """Create all tables (idempotent)."""
    Base.metadata.create_all(bind=engine)


def get_db():
    """FastAPI dependency — yields a DB session."""
    db = Session(engine)
    try:
        yield db
    finally:
        db.close()

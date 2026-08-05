"""
requests.py — Router for ingesting and querying incoming requests.

Endpoints:
  POST /api/requests/ingest      - Accept a new raw request, kick off agent loop (stubbed for Phase 1)
  GET  /api/requests             - List all requests (paginated, filterable)
  GET  /api/requests/{id}        - Get single request with full agent trace
  GET  /api/requests/{id}/trace  - Get just the agent decisions for a request
"""

import json
import logging
from datetime import datetime
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from backend.database import (
    AgentDecision,
    AuditLog,
    IncomingRequest,
    get_db,
)
from backend.models import (
    AgentDecisionRead,
    AuditLogRead,
    IncomingRequestCreate,
    IncomingRequestList,
    IncomingRequestRead,
    TriageResponse,
)

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/api/requests", tags=["requests"])


# ---------------------------------------------------------------------------
# POST /api/requests/ingest
# ---------------------------------------------------------------------------

@router.post("/ingest", response_model=TriageResponse, status_code=201)
def ingest_request(
    payload: IncomingRequestCreate,
    db: Session = Depends(get_db),
):
    """
    Ingest a new raw request.

    Phase 1: persists the request and returns a stub response.
    Phase 4: will kick off the full LangGraph agent loop.
    """
    # 1. Persist the incoming request
    db_request = IncomingRequest(
        raw_input=payload.raw_input,
        source=payload.source,
        status="pending",
    )
    db.add(db_request)
    db.commit()
    db.refresh(db_request)

    # 2. Write initial audit entry
    audit = AuditLog(
        request_id=db_request.id,
        event_type="REQUEST_INGESTED",
        details=json.dumps({"source": payload.source, "length": len(payload.raw_input)}),
        actor="system",
    )
    db.add(audit)
    db.commit()

    logger.info("Ingested request id=%d source=%s", db_request.id, payload.source)

    # 3. Invoke LangGraph multi-agent loop
    # Ensure .env is loaded in this worker context (guards against uvicorn import order)
    from dotenv import load_dotenv
    load_dotenv(override=False)  # override=False: don't overwrite vars already in environment
    from agents.graph import run_triage_flow
    result = run_triage_flow(
        raw_input=payload.raw_input,
        request_id=db_request.id,
        source=payload.source,
        db=db,
    )

    return TriageResponse(
        request_id=db_request.id,
        category=result.get("category", "unknown"),
        confidence=result.get("confidence", 0.0),
        escalated=result.get("escalated", False),
        ticket_id=result.get("ticket_id"),
        final_response=result.get("final_response", ""),
        audit_trail=result.get("audit_trail", []),
    )


# ---------------------------------------------------------------------------
# GET /api/requests
# ---------------------------------------------------------------------------

@router.get("", response_model=IncomingRequestList)
def list_requests(
    status: Optional[str] = Query(None, description="Filter by status"),
    source: Optional[str] = Query(None, description="Filter by source"),
    skip: int = Query(0, ge=0),
    limit: int = Query(50, ge=1, le=200),
    db: Session = Depends(get_db),
):
    """List all incoming requests with optional filters."""
    query = db.query(IncomingRequest)
    if status:
        query = query.filter(IncomingRequest.status == status)
    if source:
        query = query.filter(IncomingRequest.source == source)

    total = query.count()
    items = query.order_by(IncomingRequest.created_at.desc()).offset(skip).limit(limit).all()

    return IncomingRequestList(total=total, items=items)


# ---------------------------------------------------------------------------
# GET /api/requests/{id}
# ---------------------------------------------------------------------------

@router.get("/{request_id}", response_model=IncomingRequestRead)
def get_request(request_id: int, db: Session = Depends(get_db)):
    """Fetch a single incoming request by ID."""
    obj = db.query(IncomingRequest).filter(IncomingRequest.id == request_id).first()
    if not obj:
        raise HTTPException(status_code=404, detail=f"Request {request_id} not found")
    return obj


# ---------------------------------------------------------------------------
# GET /api/requests/{id}/trace
# ---------------------------------------------------------------------------

@router.get("/{request_id}/trace")
def get_agent_trace(request_id: int, db: Session = Depends(get_db)):
    """
    Return the full agent decision trace for a request.
    Used by the dashboard's AgentTrace component.
    """
    obj = db.query(IncomingRequest).filter(IncomingRequest.id == request_id).first()
    if not obj:
        raise HTTPException(status_code=404, detail=f"Request {request_id} not found")

    decisions = (
        db.query(AgentDecision)
        .filter(AgentDecision.request_id == request_id)
        .order_by(AgentDecision.created_at.asc())
        .all()
    )

    audit = (
        db.query(AuditLog)
        .filter(AuditLog.request_id == request_id)
        .order_by(AuditLog.created_at.asc())
        .all()
    )

    return {
        "request_id": request_id,
        "status": obj.status,
        "decisions": [AgentDecisionRead.model_validate(d) for d in decisions],
        "audit_log": [AuditLogRead.model_validate(a) for a in audit],
    }

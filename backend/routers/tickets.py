"""
tickets.py — CRUD router for tickets.

These endpoints are also mirrored by the MCP server (Phase 2),
but are exposed here for direct API access and the dashboard.

Endpoints:
  POST   /api/tickets                  - Create ticket
  GET    /api/tickets                  - List tickets (filterable)
  GET    /api/tickets/{id}             - Get single ticket
  PATCH  /api/tickets/{id}             - Update ticket fields
  POST   /api/tickets/{id}/close       - Close ticket with resolution
  DELETE /api/tickets/{id}             - Hard delete (admin only)
  GET    /api/tickets/search           - Full-text search
"""

import logging
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import or_
from sqlalchemy.orm import Session

from backend.database import Ticket, get_db
from backend.models import (
    TicketCreate,
    TicketList,
    TicketRead,
    TicketUpdate,
)

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/api/tickets", tags=["tickets"])


# ---------------------------------------------------------------------------
# POST /api/tickets
# ---------------------------------------------------------------------------

@router.post("", response_model=TicketRead, status_code=201)
def create_ticket(payload: TicketCreate, db: Session = Depends(get_db)):
    """Create a new ticket."""
    ticket = Ticket(
        title=payload.title,
        description=payload.description,
        category=payload.category,
        priority=payload.priority,
        status="open",
        assignee=payload.assignee,
        tags=payload.tags,
    )
    db.add(ticket)
    db.commit()
    db.refresh(ticket)
    logger.info("Created ticket id=%d category=%s", ticket.id, ticket.category)
    return ticket


# ---------------------------------------------------------------------------
# GET /api/tickets
# ---------------------------------------------------------------------------

@router.get("", response_model=TicketList)
def list_tickets(
    status: Optional[str] = Query(None, description="Filter by status (open|in_progress|escalated|resolved|closed)"),
    category: Optional[str] = Query(None, description="Filter by category (billing|technical|ops|unknown)"),
    priority: Optional[str] = Query(None, description="Filter by priority (low|medium|high|critical)"),
    skip: int = Query(0, ge=0),
    limit: int = Query(50, ge=1, le=200),
    db: Session = Depends(get_db),
):
    """List all tickets with optional filters."""
    query = db.query(Ticket)
    if status:
        query = query.filter(Ticket.status == status)
    if category:
        query = query.filter(Ticket.category == category)
    if priority:
        query = query.filter(Ticket.priority == priority)

    total = query.count()
    items = query.order_by(Ticket.created_at.desc()).offset(skip).limit(limit).all()
    return TicketList(total=total, items=items)


# ---------------------------------------------------------------------------
# GET /api/tickets/search  (must come BEFORE /{id} to avoid route conflict)
# ---------------------------------------------------------------------------

@router.get("/search", response_model=TicketList)
def search_tickets(
    q: str = Query(..., min_length=1, description="Search query"),
    skip: int = Query(0, ge=0),
    limit: int = Query(20, ge=1, le=100),
    db: Session = Depends(get_db),
):
    """Full-text search across ticket title + description."""
    like = f"%{q}%"
    query = db.query(Ticket).filter(
        or_(
            Ticket.title.ilike(like),
            Ticket.description.ilike(like),
            Ticket.tags.ilike(like),
        )
    )
    total = query.count()
    items = query.order_by(Ticket.created_at.desc()).offset(skip).limit(limit).all()
    return TicketList(total=total, items=items)


# ---------------------------------------------------------------------------
# GET /api/tickets/{id}
# ---------------------------------------------------------------------------

@router.get("/{ticket_id}", response_model=TicketRead)
def get_ticket(ticket_id: int, db: Session = Depends(get_db)):
    """Fetch a single ticket by ID."""
    ticket = _get_or_404(ticket_id, db)
    return ticket


# ---------------------------------------------------------------------------
# PATCH /api/tickets/{id}
# ---------------------------------------------------------------------------

@router.patch("/{ticket_id}", response_model=TicketRead)
def update_ticket(
    ticket_id: int,
    payload: TicketUpdate,
    db: Session = Depends(get_db),
):
    """Partial update — only supplied fields are changed."""
    ticket = _get_or_404(ticket_id, db)
    data = payload.model_dump(exclude_none=True)
    for field, value in data.items():
        setattr(ticket, field, value)
    db.commit()
    db.refresh(ticket)
    logger.info("Updated ticket id=%d fields=%s", ticket_id, list(data.keys()))
    return ticket


# ---------------------------------------------------------------------------
# POST /api/tickets/{id}/close
# ---------------------------------------------------------------------------

@router.post("/{ticket_id}/close", response_model=TicketRead)
def close_ticket(
    ticket_id: int,
    resolution: str = Query(..., min_length=5, description="Resolution summary"),
    db: Session = Depends(get_db),
):
    """Close a ticket with a resolution note."""
    ticket = _get_or_404(ticket_id, db)
    ticket.status = "closed"
    ticket.resolution = resolution
    db.commit()
    db.refresh(ticket)
    logger.info("Closed ticket id=%d", ticket_id)
    return ticket


# ---------------------------------------------------------------------------
# DELETE /api/tickets/{id}
# ---------------------------------------------------------------------------

@router.delete("/{ticket_id}", status_code=204)
def delete_ticket(ticket_id: int, db: Session = Depends(get_db)):
    """Hard delete a ticket (admin use — consider soft delete in production)."""
    ticket = _get_or_404(ticket_id, db)
    db.delete(ticket)
    db.commit()
    logger.warning("Deleted ticket id=%d", ticket_id)


# ---------------------------------------------------------------------------
# Internal helper
# ---------------------------------------------------------------------------

def _get_or_404(ticket_id: int, db: Session) -> Ticket:
    ticket = db.query(Ticket).filter(Ticket.id == ticket_id).first()
    if not ticket:
        raise HTTPException(status_code=404, detail=f"Ticket {ticket_id} not found")
    return ticket

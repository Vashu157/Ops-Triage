"""
main.py — FastAPI application entrypoint for Ops Triage Copilot.

Start dev server:
    uvicorn backend.main:app --reload --port 8000

API docs:
    http://localhost:8000/docs   (Swagger UI)
    http://localhost:8000/redoc  (ReDoc)
"""

import logging
import os
import time

from dotenv import load_dotenv
load_dotenv()  # Load .env before anything else reads env vars

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from backend.database import create_tables
from backend.routers import requests as requests_router
from backend.routers import tickets as tickets_router

# ---------------------------------------------------------------------------
# Logging
# ---------------------------------------------------------------------------
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)-8s | %(name)s | %(message)s",
    datefmt="%Y-%m-%dT%H:%M:%S",
)
logger = logging.getLogger(__name__)

# ---------------------------------------------------------------------------
# App
# ---------------------------------------------------------------------------
app = FastAPI(
    title="Ops Triage Copilot",
    description=(
        "Multi-agent triage system — ingests business requests, routes them through "
        "specialized LangGraph agents, retrieves context via RAG, takes actions via "
        "MCP tools, and escalates to a human when confidence is low."
    ),
    version="0.1.0",
    docs_url="/docs",
    redoc_url="/redoc",
)

# ---------------------------------------------------------------------------
# CORS — allow the React dev server (port 5173) in development
# ---------------------------------------------------------------------------
ENVIRONMENT = os.getenv("ENVIRONMENT", "development")
default_origins = "http://localhost:5173,http://localhost:3000,http://localhost:8000,http://127.0.0.1:8000"
if ENVIRONMENT == "production":
    default_origins = "*"

ALLOWED_ORIGINS = os.getenv("ALLOWED_ORIGINS", default_origins).split(",")

parsed_origins = [o.strip() for o in ALLOWED_ORIGINS if o.strip()]
allow_all = "*" in parsed_origins or not parsed_origins

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"] if allow_all else parsed_origins,
    allow_credentials=False if allow_all else True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ---------------------------------------------------------------------------
# Request timing middleware
# ---------------------------------------------------------------------------

@app.middleware("http")
async def add_process_time_header(request: Request, call_next):
    start = time.perf_counter()
    response = await call_next(request)
    duration_ms = round((time.perf_counter() - start) * 1000, 1)
    response.headers["X-Process-Time-Ms"] = str(duration_ms)
    return response


# ---------------------------------------------------------------------------
# Startup — create DB tables
# ---------------------------------------------------------------------------

@app.on_event("startup")
async def on_startup():
    logger.info("Creating database tables (if not exist)...")
    create_tables()
    logger.info("Database ready ✓")


# ---------------------------------------------------------------------------
# Routers
# ---------------------------------------------------------------------------
app.include_router(requests_router.router)
app.include_router(tickets_router.router)


# ---------------------------------------------------------------------------
# Health check + root
# ---------------------------------------------------------------------------

@app.get("/", tags=["meta"])
def root():
    return {
        "name": "Ops Triage Copilot",
        "version": "0.1.0",
        "status": "running",
        "docs": "/docs",
    }


@app.get("/health", tags=["meta"])
def health_check():
    """Used by Render / load balancers to verify the service is up."""
    return {"status": "healthy", "service": "ops-triage-copilot"}


# ---------------------------------------------------------------------------
# Global error handler (prevent stack traces leaking to clients)
# ---------------------------------------------------------------------------

@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    logger.exception("Unhandled exception: %s", exc)
    return JSONResponse(
        status_code=500,
        content={"detail": "Internal server error. Check server logs."},
    )

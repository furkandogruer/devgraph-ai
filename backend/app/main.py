"""
FastAPI application entry point.

We create the app here and include the API routers. Adding a new feature
usually means: add a router in api/ and include it here.
"""

from pathlib import Path

from dotenv import load_dotenv
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.index import router as index_router
from app.api.query import router as query_router
from app.api.scan import router as scan_router

# Load backend/.env automatically so local setup is easier.
BACKEND_DIR = Path(__file__).resolve().parents[1]
load_dotenv(BACKEND_DIR / ".env")

app = FastAPI(
    title="DevGraph AI",
    description="AI-powered developer tool for analyzing code repositories",
    version="0.1.0",
)

# Allow local frontend app to call backend from browser.
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://127.0.0.1:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Mount the scan API under /api so we can add more prefixes later (e.g. /api/query)
app.include_router(scan_router, prefix="/api")
app.include_router(index_router, prefix="/api")
app.include_router(query_router, prefix="/api")


@app.get("/")
def root():
    """Simple health/root endpoint."""
    return {"service": "DevGraph AI", "status": "ok"}

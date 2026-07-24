"""FastAPI application entrypoint for the Legal Research Engine REST API.

Run locally with:  uvicorn legal_api.main:app --reload
OpenAPI docs at:   http://localhost:8000/docs
"""

from __future__ import annotations

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from .config import get_settings
from .routers import citations, documents, health, search

settings = get_settings()

app = FastAPI(
    title="Legal Research Engine API",
    version="0.1.0",
    description=("Source-grounded legal research API. " + settings.legal_disclaimer),
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(health.router)
app.include_router(search.router)
app.include_router(citations.router)
app.include_router(documents.router)


@app.get("/")
def root() -> dict[str, str]:
    return {
        "name": "Legal Research Engine API",
        "docs": "/docs",
        "disclaimer": settings.legal_disclaimer,
    }

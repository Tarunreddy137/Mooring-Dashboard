"""
Mooring Operations — FastAPI Backend
Run: uvicorn backend.main:app --reload --port 8000
Docs: http://localhost:8000/docs
"""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from backend.core.config import settings
from backend.api.v1.router import router as v1_router

app = FastAPI(
    title=settings.app_name,
    version=settings.app_version,
    description="RESTful API for mooring operations — environment, motion, tension, heatmap, docking, decision & jetty domains.",
    docs_url="/docs",
    redoc_url="/redoc",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],   # tighten in production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(v1_router)


@app.get("/health", tags=["Health"])
def health():
    return {"status": "ok", "version": settings.app_version}


@app.get("/", tags=["Health"])
def root():
    return {"message": f"⚓ {settings.app_name} v{settings.app_version} — visit /docs"}

from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.coaching import router as coaching_router
from app.api.coding import router as coding_router
from app.api.interview import router as interview_router
from app.api.resume import router as resume_router
from app.config import get_settings
from app.db import init_db
from app.utils.logging import get_logger
from app.websocket.interview_ws import router as interview_ws_router

logger = get_logger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()
    logger.info("AI Interview module started")
    yield
    logger.info("AI Interview module shutting down")


app = FastAPI(
    title="AI Interview Module",
    description="Self-contained AI interview feature (Phase 1: text-based conversational core).",
    version="0.1.0",
    lifespan=lifespan,
)

settings = get_settings()
app.add_middleware(
    CORSMiddleware,
    allow_origins=[o.strip() for o in settings.cors_allow_origins.split(",") if o.strip()],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(interview_router)
app.include_router(interview_ws_router)
app.include_router(coding_router)
app.include_router(resume_router)
app.include_router(coaching_router)


@app.get("/api/ai-interview/health")
async def health() -> dict:
    return {"status": "ok"}

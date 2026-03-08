from __future__ import annotations
import logging
from contextlib import asynccontextmanager
from typing import AsyncGenerator
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from app.api.routers import question_router, session_router
from app.config import get_settings
from app.database import close_db, connect_db

logging.basicConfig(level=logging.INFO, format="%(asctime)s | %(levelname)s | %(message)s")

@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncGenerator[None, None]:
    await connect_db()
    yield
    await close_db()

def create_app() -> FastAPI:
    settings = get_settings()
    app = FastAPI(title="GRE Adaptive Diagnostic Engine", version="1.0.0", lifespan=lifespan)
    app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"])
    app.include_router(session_router)
    app.include_router(question_router)

    @app.get("/health", tags=["Meta"])
    async def health() -> JSONResponse:
        return JSONResponse({"status": "ok"})

    return app

app = create_app()

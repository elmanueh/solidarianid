from contextlib import asynccontextmanager
from typing import AsyncGenerator

import anyio
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware


from src.infrastructure.persistence.database import create_schema, dispose_engine
from src.infrastructure.presentation.rest.exception_handlers import (
    register_exception_handlers,
)
from src.infrastructure.presentation.rest.routes import router as summary_router
from src.infrastructure.summarization.qwen_summarizer import QwenSummarizer
from src.shared.config.settings import get_settings

settings = get_settings()


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncGenerator[None, None]:
    if settings.auto_create_schema:
        await create_schema()

    summarizer = QwenSummarizer(settings)
    await anyio.to_thread.run_sync(summarizer.warm_up)
    app.state.summarizer = summarizer

    yield
    await dispose_engine()


app = FastAPI(
    title=settings.app_name,
    version=settings.app_version,
    lifespan=lifespan,
)
register_exception_handlers(app)
app.include_router(summary_router)



app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/health")
async def health() -> dict[str, str]:
    return {"status": "ok"}

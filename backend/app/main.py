from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.routes import health, interview, job_description, report, resume, speech
from app.config import get_settings
from app.db.database import init_db
from app.utils.logger import get_logger

settings = get_settings()
logger = get_logger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    for d in (settings.UPLOAD_DIR, settings.AUDIO_DIR, settings.CHROMA_PERSIST_DIR):
        Path(d).mkdir(parents=True, exist_ok=True)
    init_db()
    logger.info("%s started in %s mode.", settings.APP_NAME, settings.ENV)
    yield
    logger.info("%s shutting down.", settings.APP_NAME)


def create_app() -> FastAPI:
    app = FastAPI(
        title=settings.APP_NAME,
        version="1.0.0",
        description="AI Interview Assistant — LangChain-orchestrated RAG interview platform.",
        lifespan=lifespan,
    )

    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.CORS_ORIGINS,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    app.include_router(health.router, prefix=settings.API_V1_PREFIX)
    app.include_router(resume.router, prefix=settings.API_V1_PREFIX)
    app.include_router(job_description.router, prefix=settings.API_V1_PREFIX)
    app.include_router(interview.router, prefix=settings.API_V1_PREFIX)
    app.include_router(speech.router, prefix=settings.API_V1_PREFIX)
    app.include_router(report.router, prefix=settings.API_V1_PREFIX)

    return app


app = create_app()

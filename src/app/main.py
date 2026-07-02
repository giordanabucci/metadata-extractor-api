from contextlib import asynccontextmanager
from fastapi import FastAPI
from app.api.routes import router
from app.core.logging import setup_logging

logger = setup_logging()

@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("Application startup.")
    yield
    logger.info("Application shutdown.")

app = FastAPI(
    title="Scientific Metadata Extractor",
    description="API to extract structured metadata from PDF scientific papers.",
    version="0.1.0",
    lifespan=lifespan
)

app.include_router(router, prefix="/api/v1")
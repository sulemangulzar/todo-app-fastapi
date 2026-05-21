from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.database import create_all_tables
from app.routers import todos

API_PREFIX = "/api/v1"


@asynccontextmanager
async def lifespan(app: FastAPI):
    create_all_tables()
    yield


app = FastAPI(
    title="Todo API",
    description=(
        "A clean, fully-featured REST API for managing todos. "
        "Built with **FastAPI** and **SQLModel**."
    ),
    version="1.0.0",
    lifespan=lifespan,
    docs_url="/docs",
    redoc_url="/redoc",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(todos.router, prefix=API_PREFIX)


@app.get("/", tags=["Health"], summary="Health check")
def root() -> dict:
    return {
        "status": "ok",
        "message": "Todo API is running",
        "docs": "/docs",
        "version": app.version,
    }

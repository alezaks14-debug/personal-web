"""AI Knowledge Distiller — FastAPI entry point."""
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.database import init_db
from app.routers import upload, tasks, skills


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Startup: init database tables."""
    init_db()
    yield


app = FastAPI(
    title="AI Knowledge Distiller",
    version="0.1.0",
    lifespan=lifespan,
)

# CORS: allow frontend dev server
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://127.0.0.1:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(upload.router)
app.include_router(tasks.router)
app.include_router(skills.router)


@app.get("/api/health")
def health():
    return {"status": "ok"}

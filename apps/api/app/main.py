from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import settings
from app.routers import health, projects, render
from app.services.project_store import ensure_dirs

app = FastAPI(title="AI-ShortGen API", version="0.1.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origin_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.on_event("startup")
def on_startup():
    ensure_dirs()


app.include_router(health.router)
app.include_router(projects.router)
app.include_router(render.router)

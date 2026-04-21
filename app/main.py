from __future__ import annotations

from fastapi import FastAPI
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from .routers import health, recommend

app = FastAPI(title="RAG Job Recommendation System", version="0.1.0")

app.include_router(health.router)
app.include_router(recommend.router)

app.mount("/static", StaticFiles(directory="app/static"), name="static")


@app.get("/")
def index():
    return FileResponse("app/static/index.html")

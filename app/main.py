from __future__ import annotations

from pathlib import Path

from fastapi import FastAPI
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from .routers import health, recommend

app = FastAPI(title="RAG Job Recommendation System", version="0.1.0")

app.include_router(health.router)
app.include_router(recommend.router)

# 生产模式：提供 Vue 构建产物
vue_dist = Path(__file__).parent.parent / "frontend" / "dist"
if vue_dist.is_dir():
    app.mount("/assets", StaticFiles(directory=vue_dist / "assets"), name="assets")

    @app.get("/")
    async def index():
        return FileResponse(vue_dist / "index.html")

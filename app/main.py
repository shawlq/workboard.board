from __future__ import annotations

from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse, HTMLResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from app import services
from app.config import ROOT, load_settings, save_order

STATIC_DIR = ROOT / "static"

app = FastAPI(title="Home Board", version="1.0.0")
app.mount("/static", StaticFiles(directory=str(STATIC_DIR)), name="static")


class OrderIn(BaseModel):
    order: list[str] | None = Field(default=None, min_length=1)
    models_order: list[str] | None = Field(default=None, min_length=1)


@app.get("/", response_class=HTMLResponse)
async def index() -> HTMLResponse:
    index_path = STATIC_DIR / "index.html"
    return HTMLResponse(
        index_path.read_text(encoding="utf-8"),
        headers={
            "Cache-Control": "no-store, no-cache, must-revalidate",
            "Pragma": "no-cache",
        },
    )


@app.get("/favicon.ico", include_in_schema=False)
async def favicon() -> FileResponse:
    return FileResponse(STATIC_DIR / "favicon.ico", media_type="image/x-icon")


@app.get("/api/apps")
async def api_apps() -> dict:
    cfg = load_settings()
    apps = await services.list_apps(cfg)
    models = await services.list_models(cfg)
    return {
        "apps": apps,
        "order": cfg.order,
        "models": models,
        "models_order": cfg.models_order,
    }


@app.get("/api/apps/{app_id}/status")
async def api_status(app_id: str) -> dict:
    cfg = load_settings()
    if cfg.resolve(app_id) is None:
        raise HTTPException(status_code=404, detail=f"unknown app: {app_id}")
    return await services.detailed_status(app_id, cfg)


@app.post("/api/apps/{app_id}/start")
async def api_start(app_id: str) -> dict:
    cfg = load_settings()
    if cfg.resolve(app_id) is None:
        raise HTTPException(status_code=404, detail=f"unknown app: {app_id}")
    return await services.start_app(app_id, cfg)


@app.post("/api/apps/{app_id}/stop")
async def api_stop(app_id: str) -> dict:
    cfg = load_settings()
    if cfg.resolve(app_id) is None:
        raise HTTPException(status_code=404, detail=f"unknown app: {app_id}")
    return await services.stop_app(app_id, cfg)


@app.put("/api/order")
async def api_order(body: OrderIn) -> dict:
    if body.order is None and body.models_order is None:
        raise HTTPException(status_code=400, detail="order or models_order required")
    cfg = save_order(body.order, body.models_order)
    apps = await services.list_apps(cfg)
    models = await services.list_models(cfg)
    return {
        "ok": True,
        "order": cfg.order,
        "apps": apps,
        "models_order": cfg.models_order,
        "models": models,
    }

from pathlib import Path

from fastapi import Depends, FastAPI
from fastapi.responses import FileResponse, RedirectResponse
from fastapi.staticfiles import StaticFiles

from AIStockPredictor.api.endpoints import router
from AIStockPredictor.api.security import authenticate_request
from AIStockPredictor.api.usage import get_usage

BASE_DIR = Path(__file__).resolve().parent
FRONTEND_DIR = BASE_DIR / "frontend"
ADMIN_DIR = FRONTEND_DIR / "admin"

app = FastAPI(
    title="Stock Predictor API",
    description="API for stock price prediction using Chronos-T5",
    version="1.0.0",
)


# Root redirect to frontend
@app.get("/")
async def root():
    return RedirectResponse(url="/AIStockPredictor/")


# Admin page
@app.get("/admin")
@app.get("/AIStockPredictor/admin")
async def admin_page():
    return FileResponse(ADMIN_DIR / "index.html")


# API endpoints
app.include_router(
    router,
    dependencies=[Depends(authenticate_request)],
)


# Usage statistics
@app.get("/usage")
async def usage(api_key: str = Depends(authenticate_request)):
    return get_usage(api_key)


app.mount(
    "/AIStockPredictor",
    StaticFiles(directory=str(FRONTEND_DIR), html=True),
    name="frontend",
)
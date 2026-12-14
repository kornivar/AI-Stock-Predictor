from fastapi import FastAPI
from api.endpoints import router
from fastapi.staticfiles import StaticFiles

app = FastAPI(
    title="Stock Predictor API",
    description="API for stock price prediction using Chronos-T5",
    version="1.0.0"
)

# API endpoints
app.include_router(router)

# Frontend
app.mount(
    "/",
    StaticFiles(directory="frontend", html=True),
    name="frontend"
)
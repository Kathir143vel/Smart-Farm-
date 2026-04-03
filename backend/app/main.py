from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI(title="AgriAI API", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

from app.routers import ndvi, soil, pest, chat, alerts
app.include_router(ndvi.router,   prefix="/ndvi",   tags=["NDVI Risk"])
app.include_router(soil.router,   prefix="/soil",   tags=["Soil Analysis"])
app.include_router(pest.router,   prefix="/pest",   tags=["Pest Detection"])
app.include_router(chat.router,   prefix="/chat",   tags=["AI Advisor"])
app.include_router(alerts.router, prefix="/alerts", tags=["Alerts"])

@app.get("/health")
def health():
    return {"status": "ok", "service": "AgriAI API", "version": "1.0.0"}

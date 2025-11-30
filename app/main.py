from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from app.database import init_db
from app.routers import subscriptions, transactions, pause_periods, analytics, export_router
import os

app = FastAPI(title="Subscription Cost Tracker", version="1.0.0")

# Initialize database on startup
@app.on_event("startup")
def startup_event():
    init_db()

# Include routers
app.include_router(subscriptions.router, prefix="/api/subscriptions", tags=["subscriptions"])
app.include_router(transactions.router, prefix="/api/transactions", tags=["transactions"])
app.include_router(pause_periods.router, prefix="/api/pause-periods", tags=["pause-periods"])

app.include_router(analytics.router, prefix="/api/analytics", tags=["analytics"])
app.include_router(export_router.router, prefix="/api/export", tags=["export"])

# Serve static files
if os.path.exists("app/static"):
    app.mount("/static", StaticFiles(directory="app/static"), name="static")

# Serve index.html at root
@app.get("/")
async def read_root():
    if os.path.exists("app/static/index.html"):
        return FileResponse("app/static/index.html")
    return {"message": "Subscription Cost Tracker API", "docs": "/docs"}

@app.get("/health")
async def health_check():
    return {"status": "healthy"}

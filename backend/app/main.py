import os
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from app.api.v1 import api_v1_router
from app.api.v1.health import router as health_router
from app.core.config import settings
from app.core.database import Base, engine

# Ensure database tables exist on startup
Base.metadata.create_all(bind=engine)

# Ensure upload directory exists
os.makedirs(settings.storage_dir, exist_ok=True)

app = FastAPI(
    title=settings.app_name,
    version=settings.app_version,
    description="Counterfeit Pesticide Detection Platform REST API",
    openapi_url="/openapi.json",
)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Allow all for development & mobile testing
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Serve uploaded static images
app.mount("/static/uploads", StaticFiles(directory=settings.storage_dir), name="uploads")

# Include Routers
app.include_router(health_router, tags=["Health"])
app.include_router(api_v1_router)


@app.get("/")
def root():
    return {
        "message": "Welcome to Counterfeit Pesticide Detection API",
        "docs": "/docs",
        "health": "/health",
        "version": settings.app_version,
    }


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="0.0.0.0", port=8000)

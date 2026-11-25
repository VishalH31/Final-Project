from fastapi import APIRouter
from app.api.v1.health import router as health_router
from app.api.v1.verifications import router as verifications_router
from app.api.v1.products import router as products_router
from app.api.v1.ingest import router as ingest_router

api_v1_router = APIRouter(prefix="/v1")
api_v1_router.include_router(health_router, tags=["Health"])
api_v1_router.include_router(verifications_router, tags=["Verifications"])
api_v1_router.include_router(products_router, tags=["Products"])
api_v1_router.include_router(ingest_router, tags=["Ingest"])

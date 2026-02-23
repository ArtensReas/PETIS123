from __future__ import annotations

from fastapi import APIRouter

from app.api.routes.animals import router as animals_router
from app.api.routes.bids import router as bids_router

api_router = APIRouter(prefix="/api")
api_router.include_router(animals_router, prefix="/animals", tags=["animals"])
api_router.include_router(bids_router, prefix="/bids", tags=["bids"])

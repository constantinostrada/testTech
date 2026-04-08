"""
Top-level API v1 router — registers all sub-routers.
"""

from fastapi import APIRouter

from app.api.v1.endpoints import auth, inference, metrics, users

api_router = APIRouter()

api_router.include_router(auth.router,      prefix="/auth",      tags=["Auth"])
api_router.include_router(users.router,     prefix="/users",     tags=["Users"])
api_router.include_router(inference.router, prefix="/inference", tags=["Inference"])
api_router.include_router(metrics.router,   prefix="/metrics",   tags=["Metrics"])

"""API routes module."""

from .routes import router as api_router, set_firestore_service
from .websocket import router as websocket_router, set_services as set_websocket_services

__all__ = [
    "api_router",
    "websocket_router",
    "set_firestore_service",
    "set_websocket_services"
]

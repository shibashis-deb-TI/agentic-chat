"""REST API routes for session management."""

from fastapi import APIRouter, HTTPException, Depends
from typing import Dict, Any

from ..models import CreateSessionRequest, CreateSessionResponse, GetSessionResponse
from ..services import FirestoreService


router = APIRouter(prefix="/api")


# Dependency to get services (will be set by main app)
_firestore_service: FirestoreService = None


def set_firestore_service(service: FirestoreService):
    """Set the Firestore service instance."""
    global _firestore_service
    _firestore_service = service


def get_firestore_service() -> FirestoreService:
    """Get Firestore service dependency."""
    if _firestore_service is None:
        raise HTTPException(status_code=500, detail="Service not initialized")
    return _firestore_service


@router.post("/sessions", response_model=CreateSessionResponse)
async def create_session(
    request: CreateSessionRequest,
    firestore_service: FirestoreService = Depends(get_firestore_service)
):
    """
    Create a new enrollment session.

    Returns:
        CreateSessionResponse: Session ID and metadata
    """
    try:
        result = await firestore_service.create_session()
        return CreateSessionResponse(**result)
    except Exception as e:
        import traceback
        print(f"ERROR creating session: {str(e)}")
        print(traceback.format_exc())
        raise HTTPException(status_code=500, detail=f"Failed to create session: {str(e)}")


@router.get("/sessions/{session_id}", response_model=GetSessionResponse)
async def get_session(
    session_id: str,
    firestore_service: FirestoreService = Depends(get_firestore_service)
):
    """
    Retrieve an enrollment session by ID.

    Args:
        session_id: Session identifier

    Returns:
        GetSessionResponse: Session data or error
    """
    try:
        session_data = await firestore_service.get_session(session_id)

        if session_data:
            return GetSessionResponse(
                success=True,
                session_data=session_data
            )
        else:
            return GetSessionResponse(
                success=False,
                error="Session not found or expired"
            )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to retrieve session: {str(e)}")


@router.get("/health")
async def health_check():
    """Health check endpoint."""
    return {"status": "healthy", "service": "nrg-enrollment-backend"}

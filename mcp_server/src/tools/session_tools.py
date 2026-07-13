"""Session management tools for Firestore."""

from datetime import datetime, timedelta
from typing import Optional
import os
import asyncio

# Import Firestore client (will be initialized when needed)
try:
    from google.cloud import firestore
    FIRESTORE_AVAILABLE = True
except ImportError:
    FIRESTORE_AVAILABLE = False
    print("Warning: google-cloud-firestore not installed. Session tools will not work.")

from ..config import SESSION_TTL_HOURS, SESSION_COLLECTION

# Global Firestore client
_firestore_client: Optional[any] = None


def _create_firestore_client():
    """Synchronous function to create Firestore client (runs in thread pool)."""
    import sys
    print(f"[TOOL] Creating new Firestore client in thread pool...", file=sys.stderr, flush=True)
    print(f"[TOOL] GOOGLE_APPLICATION_CREDENTIALS={os.environ.get('GOOGLE_APPLICATION_CREDENTIALS')}", file=sys.stderr, flush=True)
    print(f"[TOOL] Current working directory: {os.getcwd()}", file=sys.stderr, flush=True)
    try:
        # Firestore Client with explicit timeout settings
        client = firestore.Client()
        print(f"[TOOL] Firestore client created successfully", file=sys.stderr, flush=True)
        return client
    except Exception as e:
        print(f"[TOOL] ERROR creating Firestore client: {e}", file=sys.stderr, flush=True)
        import traceback
        traceback.print_exc(file=sys.stderr)
        raise


async def get_firestore_client():
    """Get or create Firestore client (async-safe)."""
    import sys
    global _firestore_client

    if not FIRESTORE_AVAILABLE:
        raise RuntimeError("Firestore client not available. Install google-cloud-firestore.")

    if _firestore_client is None:
        print(f"[TOOL] Initializing Firestore client async...", file=sys.stderr, flush=True)
        # Run blocking client creation in thread pool with timeout
        try:
            _firestore_client = await asyncio.wait_for(
                asyncio.to_thread(_create_firestore_client),
                timeout=60.0  # 60 second timeout for client initialization
            )
        except asyncio.TimeoutError:
            print(f"[TOOL] Firestore client initialization timed out after 60s", file=sys.stderr, flush=True)
            raise RuntimeError("Firestore client initialization timeout")

    return _firestore_client


async def save_session(session_id: str, session_data: dict) -> dict:
    """
    Saves a new customer enrollment session to Firestore with 24-hour TTL.

    Args:
        session_id: Unique session identifier
        session_data: Session state data including language, step, customer info, etc.

    Returns:
        dict: Success confirmation with session metadata
    """
    import sys
    print(f"[TOOL] save_session called with session_id={session_id}", file=sys.stderr, flush=True)
    try:
        print(f"[TOOL] Getting Firestore client...", file=sys.stderr, flush=True)
        db = await get_firestore_client()
        print(f"[TOOL] Got client, accessing collection: {SESSION_COLLECTION}", file=sys.stderr, flush=True)
        collection = db.collection(SESSION_COLLECTION)

        print(f"[TOOL] Preparing session document...", file=sys.stderr, flush=True)
        now = datetime.utcnow()
        expires_at = now + timedelta(hours=SESSION_TTL_HOURS)

        # Prepare session document
        session_doc = {
            "session_id": session_id,
            "created_at": now.isoformat() + "Z",
            "expires_at": expires_at.isoformat() + "Z",
            "last_updated": now.isoformat() + "Z",
            "state": session_data.get("state", {}),
            "conversation_history": session_data.get("conversation_history", [])
        }

        # Save to Firestore (run blocking operation in thread pool)
        print(f"[TOOL] Saving to Firestore...", file=sys.stderr, flush=True)
        await asyncio.to_thread(collection.document(session_id).set, session_doc)
        print(f"[TOOL] Save successful!", file=sys.stderr, flush=True)

        return {
            "success": True,
            "session_id": session_id,
            "created_at": session_doc["created_at"],
            "expires_at": session_doc["expires_at"],
            "message": "Session saved successfully"
        }

    except Exception as e:
        print(f"[TOOL] ERROR in save_session: {str(e)}", file=sys.stderr, flush=True)
        import traceback
        traceback.print_exc(file=sys.stderr)
        return {
            "success": False,
            "error": f"Failed to save session: {str(e)}",
            "error_code": "SESSION_SAVE_ERROR"
        }


async def get_session(session_id: str) -> dict:
    """
    Retrieves an existing enrollment session from Firestore.

    Args:
        session_id: Session identifier to retrieve

    Returns:
        dict: Complete session state or error if not found/expired
    """
    try:
        db = await get_firestore_client()
        collection = db.collection(SESSION_COLLECTION)

        # Get session document (run blocking operation in thread pool)
        doc_ref = collection.document(session_id)
        doc = await asyncio.to_thread(doc_ref.get)

        if not doc.exists:
            return {
                "success": False,
                "error": "Session not found",
                "error_code": "SESSION_NOT_FOUND",
                "session_id": session_id
            }

        session_data = doc.to_dict()

        # Check if session has expired
        expires_at = datetime.fromisoformat(session_data["expires_at"].replace("Z", "+00:00"))
        now = datetime.utcnow().replace(tzinfo=expires_at.tzinfo)

        if now > expires_at:
            # Session expired, delete it (run blocking operation in thread pool)
            await asyncio.to_thread(doc_ref.delete)
            return {
                "success": False,
                "error": "Session has expired",
                "error_code": "SESSION_EXPIRED",
                "session_id": session_id,
                "expired_at": session_data["expires_at"]
            }

        return {
            "success": True,
            "session_data": session_data
        }

    except Exception as e:
        return {
            "success": False,
            "error": f"Failed to retrieve session: {str(e)}",
            "error_code": "SESSION_GET_ERROR",
            "session_id": session_id
        }


async def update_session(session_id: str, updates: dict) -> dict:
    """
    Updates an existing enrollment session in Firestore.

    Args:
        session_id: Session identifier
        updates: Fields to update in the session (partial update)

    Returns:
        dict: Updated session confirmation
    """
    try:
        db = await get_firestore_client()
        collection = db.collection(SESSION_COLLECTION)

        # Get current session first (run blocking operation in thread pool)
        doc_ref = collection.document(session_id)
        doc = await asyncio.to_thread(doc_ref.get)

        if not doc.exists:
            return {
                "success": False,
                "error": "Session not found",
                "error_code": "SESSION_NOT_FOUND",
                "session_id": session_id
            }

        # Prepare update data
        update_data = {
            "last_updated": datetime.utcnow().isoformat() + "Z"
        }

        # Update nested fields in state
        if "state" in updates:
            current_data = doc.to_dict()
            current_state = current_data.get("state", {})

            # Merge state updates
            for key, value in updates["state"].items():
                current_state[key] = value

            update_data["state"] = current_state

        # Update conversation history
        if "conversation_history" in updates:
            current_data = doc.to_dict()
            current_history = current_data.get("conversation_history", [])

            # Append new messages
            if isinstance(updates["conversation_history"], list):
                current_history.extend(updates["conversation_history"])
            else:
                current_history.append(updates["conversation_history"])

            update_data["conversation_history"] = current_history

        # Perform update (run blocking operation in thread pool)
        await asyncio.to_thread(doc_ref.update, update_data)

        return {
            "success": True,
            "session_id": session_id,
            "updated_at": update_data["last_updated"],
            "message": "Session updated successfully"
        }

    except Exception as e:
        return {
            "success": False,
            "error": f"Failed to update session: {str(e)}",
            "error_code": "SESSION_UPDATE_ERROR",
            "session_id": session_id
        }


# Tool definitions for MCP
SAVE_SESSION_TOOL = {
    "name": "save_session",
    "description": "Saves a new customer enrollment session to Firestore with 24-hour TTL. Creates a new session document with initial state and conversation history.",
    "inputSchema": {
        "type": "object",
        "properties": {
            "session_id": {
                "type": "string",
                "description": "Unique session identifier (UUID)"
            },
            "session_data": {
                "type": "object",
                "description": "Session state data",
                "properties": {
                    "state": {
                        "type": "object",
                        "description": "Current enrollment state",
                        "properties": {
                            "language": {"type": ["string", "null"], "enum": ["en", "es", None]},
                            "current_step": {"type": "integer", "minimum": 1, "maximum": 5},
                            "customer_data": {"type": "object"},
                            "validation_result": {"type": ["object", "null"]},
                            "service_check_result": {"type": ["object", "null"]},
                            "enrollment_complete": {"type": "boolean"}
                        }
                    },
                    "conversation_history": {
                        "type": "array",
                        "description": "Array of conversation messages",
                        "items": {"type": "object"}
                    }
                }
            }
        },
        "required": ["session_id", "session_data"]
    }
}

GET_SESSION_TOOL = {
    "name": "get_session",
    "description": "Retrieves an existing enrollment session from Firestore. Returns complete session state or error if session not found or expired.",
    "inputSchema": {
        "type": "object",
        "properties": {
            "session_id": {
                "type": "string",
                "description": "Session identifier to retrieve"
            }
        },
        "required": ["session_id"]
    }
}

UPDATE_SESSION_TOOL = {
    "name": "update_session",
    "description": "Updates an existing enrollment session in Firestore. Performs partial update of session state and/or appends to conversation history.",
    "inputSchema": {
        "type": "object",
        "properties": {
            "session_id": {
                "type": "string",
                "description": "Session identifier"
            },
            "updates": {
                "type": "object",
                "description": "Fields to update in the session",
                "properties": {
                    "state": {
                        "type": "object",
                        "description": "State fields to update (partial)"
                    },
                    "conversation_history": {
                        "description": "New message(s) to append to history (single object or array)",
                    }
                }
            }
        },
        "required": ["session_id", "updates"]
    }
}

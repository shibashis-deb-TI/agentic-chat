"""Firestore service for session management (wrapper for MCP tools)."""

import uuid
from datetime import datetime, timedelta
from typing import Optional, Dict, Any

# This service primarily calls MCP tools for Firestore operations
# but provides a convenient Python interface


class FirestoreService:
    """Service for Firestore operations via MCP tools."""

    def __init__(self, mcp_client):
        """
        Initialize Firestore service.

        Args:
            mcp_client: MCP client instance for making tool calls
        """
        self.mcp_client = mcp_client

    async def create_session(self, language: Optional[str] = None) -> Dict[str, Any]:
        """
        Create a new enrollment session.

        Args:
            language: Optional initial language selection

        Returns:
            dict: Session creation result with session_id
        """
        session_id = str(uuid.uuid4())

        now = datetime.utcnow()
        expires_at = now + timedelta(hours=24)

        initial_state = {
            "state": {
                "language": language,
                "current_step": 1 if not language else 2,
                "customer_data": {},
                "validation_result": None,
                "service_check_result": None,
                "enrollment_complete": False
            },
            "conversation_history": []
        }

        # Call MCP save_session tool
        result = await self.mcp_client.call_tool(
            "save_session",
            {
                "session_id": session_id,
                "session_data": initial_state
            }
        )

        if result.get("success"):
            return {
                "session_id": session_id,
                "created_at": result.get("created_at"),
                "expires_at": result.get("expires_at")
            }
        else:
            raise Exception(f"Failed to create session: {result.get('error')}")

    async def get_session(self, session_id: str) -> Optional[Dict[str, Any]]:
        """
        Retrieve a session by ID.

        Args:
            session_id: Session identifier

        Returns:
            dict: Session data or None if not found
        """
        result = await self.mcp_client.call_tool(
            "get_session",
            {"session_id": session_id}
        )

        if result.get("success"):
            return result.get("session_data")
        else:
            return None

    async def update_session(
        self,
        session_id: str,
        state_updates: Optional[Dict[str, Any]] = None,
        new_messages: Optional[list] = None
    ) -> bool:
        """
        Update a session with new state or messages.

        Args:
            session_id: Session identifier
            state_updates: Dictionary of state fields to update
            new_messages: List of new messages to append

        Returns:
            bool: True if update successful
        """
        updates = {}

        if state_updates:
            updates["state"] = state_updates

        if new_messages:
            updates["conversation_history"] = new_messages

        if not updates:
            return True  # Nothing to update

        result = await self.mcp_client.call_tool(
            "update_session",
            {
                "session_id": session_id,
                "updates": updates
            }
        )

        return result.get("success", False)

    async def add_message(
        self,
        session_id: str,
        role: str,
        content: str
    ) -> bool:
        """
        Add a single message to conversation history.

        Args:
            session_id: Session identifier
            role: Message role ('user' or 'assistant')
            content: Message content

        Returns:
            bool: True if successful
        """
        message = {
            "role": role,
            "content": content,
            "timestamp": datetime.utcnow().isoformat() + "Z"
        }

        return await self.update_session(
            session_id=session_id,
            new_messages=[message]
        )

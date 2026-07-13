"""WebSocket handler for real-time chat."""

import json
from fastapi import APIRouter, WebSocket, WebSocketDisconnect
from typing import Dict

from ..services import AgentService, FirestoreService


router = APIRouter()


# Service instances (will be set by main app)
_agent_service: AgentService = None
_firestore_service: FirestoreService = None


def set_services(agent_service: AgentService, firestore_service: FirestoreService):
    """Set service instances."""
    global _agent_service, _firestore_service
    _agent_service = agent_service
    _firestore_service = firestore_service


@router.websocket("/ws/{session_id}")
async def websocket_endpoint(websocket: WebSocket, session_id: str):
    """
    WebSocket endpoint for real-time chat.

    Args:
        websocket: WebSocket connection
        session_id: Session identifier
    """
    await websocket.accept()

    try:
        print(f"[WS] WebSocket connected for session: {session_id}")

        # Verify session exists
        session_data = await _firestore_service.get_session(session_id)
        print(f"[WS] Session data retrieved: {session_data is not None}")

        if not session_data:
            print(f"[WS] Session not found, sending error")
            await websocket.send_json({
                "type": "error",
                "content": "Session not found or expired. Please refresh the page.",
                "timestamp": ""
            })
            await websocket.close()
            return

        # Send initial greeting if this is a new connection
        conversation_history = session_data.get("conversation_history", [])
        print(f"[WS] Conversation history length: {len(conversation_history)}")

        if not conversation_history or len(conversation_history) == 0:
            print(f"[WS] Sending initial greeting")
            initial_message = await _agent_service.get_initial_message(session_id)
            state = session_data.get("state", {})

            await websocket.send_json({
                "type": "message",
                "content": initial_message,
                "current_step": state.get("current_step", 1),
                "timestamp": ""
            })
            print(f"[WS] Initial greeting sent: {initial_message[:50]}...")

        # Handle incoming messages
        while True:
            # Receive message from client
            data = await websocket.receive_text()

            try:
                message_data = json.loads(data)
                user_message = message_data.get("content", "").strip()

                if not user_message:
                    continue

                # Send typing indicator (optional)
                await websocket.send_json({
                    "type": "status",
                    "content": "typing",
                    "timestamp": ""
                })

                # Process message with agent
                response = await _agent_service.process_message(session_id, user_message)

                # Get updated session state for current_step
                updated_session = await _firestore_service.get_session(session_id)
                current_step = 1

                if updated_session:
                    state = updated_session.get("state", {})
                    current_step = state.get("current_step", 1)

                # Send response
                await websocket.send_json({
                    "type": "message",
                    "content": response,
                    "current_step": current_step,
                    "timestamp": ""
                })

            except json.JSONDecodeError:
                await websocket.send_json({
                    "type": "error",
                    "content": "Invalid message format",
                    "timestamp": ""
                })
            except Exception as e:
                print(f"Error processing message: {e}")
                await websocket.send_json({
                    "type": "error",
                    "content": "Sorry, I encountered an error processing your message. Please try again.",
                    "timestamp": ""
                })

    except WebSocketDisconnect:
        print(f"WebSocket disconnected for session: {session_id}")
    except Exception as e:
        print(f"WebSocket error: {e}")
        try:
            await websocket.close()
        except:
            pass

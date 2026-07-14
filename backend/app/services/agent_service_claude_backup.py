"""Agent service for orchestrating Claude conversations with MCP tools."""

import json
from typing import List, Dict, Any, Optional
from anthropic import Anthropic

from ..config import settings
from ..utils import get_system_prompt, get_initial_greeting


# MCP Tool definitions for Claude API
CLAUDE_TOOLS = [
    {
        "name": "validate_address",
        "description": "Validates a customer's address. Returns standardized address or validation errors.",
        "input_schema": {
            "type": "object",
            "properties": {
                "street": {"type": "string", "description": "Street address (e.g., '123 Main St')"},
                "city": {"type": "string", "description": "City name (e.g., 'Houston')"},
                "state": {"type": "string", "description": "State abbreviation (e.g., 'TX', 'CA')"},
                "zip_code": {"type": "string", "description": "ZIP code (e.g., '77002')"}
            },
            "required": ["street", "city", "state", "zip_code"]
        }
    },
    {
        "name": "check_service_availability",
        "description": "Checks if NRG provides electricity or gas service at a validated address in the PJM market.",
        "input_schema": {
            "type": "object",
            "properties": {
                "validated_address": {
                    "type": "object",
                    "description": "The validated address object returned from validate_address tool"
                }
            },
            "required": ["validated_address"]
        }
    },
    {
        "name": "update_session",
        "description": "Updates the current enrollment session in Firestore. Use this to save progress after collecting important information.",
        "input_schema": {
            "type": "object",
            "properties": {
                "session_id": {"type": "string", "description": "Session identifier"},
                "updates": {
                    "type": "object",
                    "description": "Fields to update"
                }
            },
            "required": ["session_id", "updates"]
        }
    }
]


class AgentService:
    """Service for managing Claude agent conversations."""

    def __init__(self, mcp_client, firestore_service):
        """
        Initialize agent service.

        Args:
            mcp_client: MCP client for tool calls
            firestore_service: Firestore service for session management
        """
        self.mcp_client = mcp_client
        self.firestore_service = firestore_service
        self.anthropic = Anthropic(api_key=settings.ANTHROPIC_API_KEY)

    async def process_message(
        self,
        session_id: str,
        user_message: str
    ) -> str:
        """
        Process a user message and return agent response.

        Args:
            session_id: Session identifier
            user_message: User's message

        Returns:
            str: Agent's response
        """
        # Get session state
        session_data = await self.firestore_service.get_session(session_id)

        if not session_data:
            return "Sorry, your session has expired. Please refresh the page to start a new enrollment."

        # Extract session state
        state = session_data.get("state", {})
        conversation_history = session_data.get("conversation_history", [])

        # Build messages array for Claude
        messages = self._build_messages(conversation_history, user_message)

        # Get system prompt
        language = state.get("language", "en")
        current_step = state.get("current_step", 1)
        system_prompt = get_system_prompt(language, current_step, state)

        # Call Claude with tool use
        try:
            response = await self._call_claude_with_tools(
                session_id=session_id,
                system_prompt=system_prompt,
                messages=messages
            )

            # Save user message and assistant response to session
            await self.firestore_service.add_message(session_id, "user", user_message)
            await self.firestore_service.add_message(session_id, "assistant", response)

            return response

        except Exception as e:
            print(f"[AGENT] ERROR processing message: {e}")
            import traceback
            traceback.print_exc()
            return "I apologize, but I'm having trouble processing your request. Please try again."

    async def _call_claude_with_tools(
        self,
        session_id: str,
        system_prompt: str,
        messages: List[Dict[str, str]]
    ) -> str:
        """
        Call Claude API with tool use capability.

        Args:
            session_id: Session identifier for tool calls
            system_prompt: System prompt
            messages: Conversation messages

        Returns:
            str: Final text response from Claude
        """
        max_iterations = 10  # Prevent infinite loops
        iteration = 0

        while iteration < max_iterations:
            iteration += 1
            print(f"[AGENT] Calling Claude API (iteration {iteration})...")

            # Call Claude
            response = self.anthropic.messages.create(
                model="claude-haiku-4-5-20251001",
                max_tokens=2048,
                system=system_prompt,
                messages=messages,
                tools=CLAUDE_TOOLS
            )

            print(f"[AGENT] Stop reason: {response.stop_reason}")

            # Check if Claude wants to use tools
            if response.stop_reason == "tool_use":
                # Add Claude's response to messages
                messages.append({
                    "role": "assistant",
                    "content": response.content
                })

                # Execute tools
                tool_results = []
                for content_block in response.content:
                    if content_block.type == "tool_use":
                        tool_name = content_block.name
                        tool_input = content_block.input

                        print(f"[AGENT] Tool: {tool_name}, Input: {tool_input}")

                        # Always override session_id for update_session to use the correct one
                        if tool_name == "update_session":
                            tool_input["session_id"] = session_id

                        # Call MCP tool
                        result = await self.mcp_client.call_tool(tool_name, tool_input)
                        print(f"[AGENT] Result: {result}")

                        # Append tool result
                        tool_results.append({
                            "type": "tool_result",
                            "tool_use_id": content_block.id,
                            "content": json.dumps(result)
                        })

                # Add tool results to messages
                messages.append({
                    "role": "user",
                    "content": tool_results
                })

                # Continue loop (Claude will respond to the tool results)
            else:
                # Extract text response
                text_blocks = [block.text for block in response.content if hasattr(block, 'text')]
                return ' '.join(text_blocks)

        return "I apologize, but I'm having trouble completing this request. Please try rephrasing."

    def _build_messages(
        self,
        conversation_history: List[Dict[str, Any]],
        new_user_message: str
    ) -> List[Dict[str, str]]:
        """
        Build messages array for Claude API.

        Args:
            conversation_history: Previous conversation messages
            new_user_message: New message from user

        Returns:
            list: Messages array for Claude
        """
        messages = []

        # Add previous conversation history (limit to last 20 messages)
        recent_history = conversation_history[-20:] if len(conversation_history) > 20 else conversation_history

        for msg in recent_history:
            messages.append({
                "role": msg.get("role"),
                "content": msg.get("content")
            })

        # Add new user message
        messages.append({
            "role": "user",
            "content": new_user_message
        })

        return messages

    async def get_initial_message(self, session_id: str) -> str:
        """
        Get initial greeting message for a new session.

        Args:
            session_id: Session identifier

        Returns:
            str: Initial greeting
        """
        session_data = await self.firestore_service.get_session(session_id)

        if not session_data:
            return get_initial_greeting("en")

        state = session_data.get("state", {})
        language = state.get("language")

        greeting = get_initial_greeting(language if language else "en")

        # Save initial message if not already in history
        conversation_history = session_data.get("conversation_history", [])
        if not conversation_history:
            await self.firestore_service.add_message(session_id, "assistant", greeting)

        return greeting

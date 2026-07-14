"""Agent service for orchestrating Gemini conversations with MCP tools."""

import json
from typing import List, Dict, Any, Optional
from google import genai
from google.genai import types
from google.genai.errors import ClientError

from ..config import settings
from ..utils import get_system_prompt, get_initial_greeting


# Configure Gemini client
client = genai.Client(api_key=settings.GEMINI_API_KEY)


# MCP Tool definitions for Gemini Function Calling
GEMINI_TOOLS = [
    types.Tool(
        function_declarations=[
            types.FunctionDeclaration(
                name="validate_address",
                description="Validates a customer's address. Returns standardized address or validation errors.",
                parameters={
                    "type": "object",
                    "properties": {
                        "street": {
                            "type": "string",
                            "description": "Street address (e.g., '123 Main St')"
                        },
                        "city": {
                            "type": "string",
                            "description": "City name (e.g., 'Houston')"
                        },
                        "state": {
                            "type": "string",
                            "description": "State abbreviation (e.g., 'TX', 'CA')"
                        },
                        "zip_code": {
                            "type": "string",
                            "description": "ZIP code (e.g., '77002')"
                        }
                    },
                    "required": ["street", "city", "state", "zip_code"]
                }
            ),
            types.FunctionDeclaration(
                name="check_service_availability",
                description="Checks if NRG provides electricity or gas service at a validated address in the PJM market.",
                parameters={
                    "type": "object",
                    "properties": {
                        "validated_address": {
                            "type": "object",
                            "description": "The validated address object returned from validate_address tool"
                        }
                    },
                    "required": ["validated_address"]
                }
            ),
            types.FunctionDeclaration(
                name="update_session",
                description="Updates the current enrollment session in Firestore. Use this to save progress after collecting important information.",
                parameters={
                    "type": "object",
                    "properties": {
                        "session_id": {
                            "type": "string",
                            "description": "Session identifier"
                        },
                        "updates": {
                            "type": "object",
                            "description": "Fields to update"
                        }
                    },
                    "required": ["session_id", "updates"]
                }
            )
        ]
    )
]


class AgentService:
    """Service for managing Gemini agent conversations."""

    def __init__(self, mcp_client, firestore_service):
        """
        Initialize agent service.

        Args:
            mcp_client: MCP client for tool calls
            firestore_service: Firestore service for session management
        """
        self.mcp_client = mcp_client
        self.firestore_service = firestore_service
        self.model_name = 'gemini-2.0-flash-001'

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

        # Get system prompt
        language = state.get("language", "en")
        current_step = state.get("current_step", 1)
        system_prompt = get_system_prompt(language, current_step, state)

        # Call Gemini with tool use
        try:
            response = await self._call_gemini_with_tools(
                session_id=session_id,
                system_prompt=system_prompt,
                conversation_history=conversation_history,
                user_message=user_message
            )

            # Save user message and assistant response to session
            await self.firestore_service.add_message(session_id, "user", user_message)
            await self.firestore_service.add_message(session_id, "assistant", response)

            return response

        except ClientError as e:
            print(f"[AGENT] Gemini API error: {e}")

            # Check if it's a quota error
            if hasattr(e, 'status_code') and e.status_code == 429:
                error_message = (
                    "⚠️ API Quota Limit Reached\n\n"
                    "The Gemini API has temporarily exceeded its free tier quota. "
                    "This typically resets within 24 hours.\n\n"
                    "To continue using the service:\n"
                    "• Wait for the quota to reset (usually within 1 day)\n"
                    "• Create a new API key in a different Google Cloud project\n"
                    "• Enable billing for higher limits (~$0.000075 per 1K tokens)\n\n"
                    "Your session and data are safe. You can return later to continue your enrollment."
                )

                # Still save the user message
                await self.firestore_service.add_message(session_id, "user", user_message)
                await self.firestore_service.add_message(session_id, "assistant", error_message)

                return error_message
            else:
                # Other API errors
                return "I apologize, but I'm experiencing technical difficulties. Please try again in a moment."

        except Exception as e:
            print(f"[AGENT] ERROR processing message: {e}")
            import traceback
            traceback.print_exc()
            return "I apologize, but I'm having trouble processing your request. Please try again."

    async def _call_gemini_with_tools(
        self,
        session_id: str,
        system_prompt: str,
        conversation_history: List[Dict[str, Any]],
        user_message: str
    ) -> str:
        """
        Call Gemini API with function calling capability.

        Args:
            session_id: Session identifier for tool calls
            system_prompt: System prompt
            conversation_history: Previous conversation messages
            user_message: Current user message

        Returns:
            str: Final text response from Gemini
        """
        max_iterations = 10
        iteration = 0

        # Build conversation history
        history = self._build_gemini_history(conversation_history)

        # Add system instruction and current message
        messages = history + [
            types.Content(
                role="user",
                parts=[types.Part(text=f"{system_prompt}\n\nUser: {user_message}")]
            )
        ]

        while iteration < max_iterations:
            iteration += 1
            print(f"[AGENT] Calling Gemini API (iteration {iteration})...")

            # Generate response with tools
            response = client.models.generate_content(
                model=self.model_name,
                contents=messages,
                config=types.GenerateContentConfig(
                    tools=GEMINI_TOOLS,
                    temperature=0.7
                )
            )

            # Check for function calls
            if response.candidates and response.candidates[0].content.parts:
                parts = response.candidates[0].content.parts

                # Check if there are function calls
                function_calls = [part for part in parts if hasattr(part, 'function_call') and part.function_call]
                text_parts = [part for part in parts if hasattr(part, 'text') and part.text]

                if function_calls:
                    print(f"[AGENT] Processing {len(function_calls)} function calls...")

                    # Add model response to history
                    messages.append(response.candidates[0].content)

                    # Execute function calls and collect results
                    function_responses = []
                    for part in function_calls:
                        func_name = part.function_call.name
                        func_args = dict(part.function_call.args)

                        print(f"[AGENT] Calling function: {func_name}")
                        print(f"[AGENT] Arguments: {func_args}")

                        # Override session_id for update_session
                        if func_name == "update_session":
                            func_args["session_id"] = session_id

                        # Call MCP tool
                        try:
                            result = await self.mcp_client.call_tool(func_name, func_args)
                            print(f"[AGENT] Function result: {result}")
                            function_responses.append(
                                types.Part(
                                    function_response=types.FunctionResponse(
                                        name=func_name,
                                        response={"result": result}
                                    )
                                )
                            )
                        except Exception as e:
                            print(f"[AGENT] Function call error: {e}")
                            function_responses.append(
                                types.Part(
                                    function_response=types.FunctionResponse(
                                        name=func_name,
                                        response={"error": str(e)}
                                    )
                                )
                            )

                    # Add function responses to messages
                    messages.append(
                        types.Content(
                            role="user",
                            parts=function_responses
                        )
                    )

                    # Continue loop to get final text response
                    continue

                # If we have text response, return it
                if text_parts:
                    return "".join(part.text for part in text_parts).strip()

            # Fallback
            return "I apologize, I didn't understand. Could you please rephrase?"

        return "I apologize, but I'm having trouble completing this request. Please try rephrasing."

    def _build_gemini_history(self, conversation_history: List[Dict[str, Any]]) -> List[types.Content]:
        """
        Build chat history for Gemini API.

        Args:
            conversation_history: Previous conversation messages

        Returns:
            list: History array for Gemini
        """
        history = []

        # Limit to last 20 messages for context window
        recent_history = conversation_history[-20:] if len(conversation_history) > 20 else conversation_history

        for msg in recent_history:
            role = msg.get("role")
            content = msg.get("content")

            # Map roles to Gemini's format
            if role == "assistant":
                role = "model"

            history.append(
                types.Content(
                    role=role,
                    parts=[types.Part(text=content)]
                )
            )

        return history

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

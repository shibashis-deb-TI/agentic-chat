"""MCP tools for NRG enrollment."""

from .address_validation import validate_address, VALIDATE_ADDRESS_TOOL
from .service_check import check_service_availability, CHECK_SERVICE_AVAILABILITY_TOOL
from .session_tools import (
    save_session,
    get_session,
    update_session,
    SAVE_SESSION_TOOL,
    GET_SESSION_TOOL,
    UPDATE_SESSION_TOOL
)

# All available tools
TOOLS = [
    VALIDATE_ADDRESS_TOOL,
    CHECK_SERVICE_AVAILABILITY_TOOL,
    SAVE_SESSION_TOOL,
    GET_SESSION_TOOL,
    UPDATE_SESSION_TOOL
]

# Tool function mapping
TOOL_FUNCTIONS = {
    "validate_address": validate_address,
    "check_service_availability": check_service_availability,
    "save_session": save_session,
    "get_session": get_session,
    "update_session": update_session
}

__all__ = [
    "TOOLS",
    "TOOL_FUNCTIONS",
    "validate_address",
    "check_service_availability",
    "save_session",
    "get_session",
    "update_session"
]

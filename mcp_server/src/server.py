"""
NRG Enrollment MCP Server
Provides tools for address validation, service availability checks, and session management.
"""

import asyncio
import json
import sys
from typing import Any

from mcp.server import Server
from mcp.types import Tool, TextContent
from mcp.server.stdio import stdio_server

from .tools import TOOLS, TOOL_FUNCTIONS
from .config import SERVER_NAME, SERVER_VERSION


# Create MCP server instance
app = Server(SERVER_NAME)


@app.list_tools()
async def list_tools() -> list[Tool]:
    """List all available tools."""
    return [
        Tool(
            name=tool["name"],
            description=tool["description"],
            inputSchema=tool["inputSchema"]
        )
        for tool in TOOLS
    ]


@app.call_tool()
async def call_tool(name: str, arguments: Any) -> list[TextContent]:
    """Handle tool execution requests."""
    print(f"MCP Server received tool call: {name}", file=sys.stderr, flush=True)
    try:
        # Get the tool function
        if name not in TOOL_FUNCTIONS:
            raise ValueError(f"Unknown tool: {name}")

        tool_func = TOOL_FUNCTIONS[name]

        # Execute the tool with provided arguments
        if name == "validate_address":
            result = await tool_func(
                street=arguments.get("street"),
                city=arguments.get("city"),
                state=arguments.get("state"),
                zip_code=arguments.get("zip_code")
            )
        elif name == "check_service_availability":
            result = await tool_func(
                validated_address=arguments.get("validated_address")
            )
        elif name == "save_session":
            result = await tool_func(
                session_id=arguments.get("session_id"),
                session_data=arguments.get("session_data")
            )
        elif name == "get_session":
            result = await tool_func(
                session_id=arguments.get("session_id")
            )
        elif name == "update_session":
            result = await tool_func(
                session_id=arguments.get("session_id"),
                updates=arguments.get("updates")
            )
        else:
            raise ValueError(f"Tool implementation not found: {name}")

        # Return result as TextContent
        return [
            TextContent(
                type="text",
                text=json.dumps(result, indent=2)
            )
        ]

    except Exception as e:
        # Return error as TextContent
        error_result = {
            "success": False,
            "error": str(e),
            "error_code": "TOOL_EXECUTION_ERROR",
            "tool_name": name
        }
        return [
            TextContent(
                type="text",
                text=json.dumps(error_result, indent=2)
            )
        ]


async def main():
    """Run the MCP server using stdio transport."""
    print("MCP Server starting...", file=sys.stderr, flush=True)
    try:
        async with stdio_server() as (read_stream, write_stream):
            print("MCP Server stdio transport initialized", file=sys.stderr, flush=True)
            await app.run(
                read_stream,
                write_stream,
                app.create_initialization_options()
            )
    except Exception as e:
        print(f"MCP Server error in main: {e}", file=sys.stderr, flush=True)
        raise


if __name__ == "__main__":
    print("MCP Server __main__ block started", file=sys.stderr, flush=True)
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("MCP Server interrupted", file=sys.stderr, flush=True)
        sys.exit(0)
    except Exception as e:
        print(f"Server error: {e}", file=sys.stderr, flush=True)
        import traceback
        traceback.print_exc(file=sys.stderr)
        sys.exit(1)

"""MCP client for communicating with the MCP server subprocess."""

import asyncio
import json
import sys
import os
import platform
from typing import Any, Dict, Optional
from pathlib import Path

from ..config.settings import settings


class MCPClient:
    """Client for communicating with MCP server via stdio."""

    def __init__(self, server_path: str):
        """
        Initialize MCP client.

        Args:
            server_path: Path to MCP server Python module
        """
        self.server_path = server_path
        self.process: Optional[asyncio.subprocess.Process] = None
        self.request_id = 0
        self._lock = asyncio.Lock()  # Lock for concurrent request handling

    async def start(self):
        """Start the MCP server subprocess."""
        # Resolve the server path
        server_file = Path(self.server_path).resolve()

        if not server_file.exists():
            raise FileNotFoundError(f"MCP server not found at: {server_file}")

        # On Windows, we need to use ProactorEventLoop for subprocess support
        if platform.system() == 'Windows':
            # Check if we're using the right event loop
            loop = asyncio.get_event_loop()
            if not isinstance(loop, asyncio.ProactorEventLoop):
                print("Warning: On Windows, ProactorEventLoop is recommended for subprocess support")

        # Start the MCP server as a subprocess
        try:
            # Build environment with credentials
            env = os.environ.copy()

            # Explicitly set Firestore credentials path for MCP server subprocess
            if settings.GOOGLE_APPLICATION_CREDENTIALS:
                # Resolve to absolute path from backend directory
                creds_path = Path(settings.GOOGLE_APPLICATION_CREDENTIALS)
                if not creds_path.is_absolute():
                    # Resolve relative to backend directory
                    backend_dir = Path(__file__).parent.parent.parent
                    creds_path = (backend_dir / creds_path).resolve()

                env['GOOGLE_APPLICATION_CREDENTIALS'] = str(creds_path)
                print(f"Setting MCP subprocess GOOGLE_APPLICATION_CREDENTIALS={env['GOOGLE_APPLICATION_CREDENTIALS']}")

            # On Windows, we can optionally hide the console window
            kwargs = {
                "cwd": str(server_file.parent.parent),  # mcp_server directory
                "stdin": asyncio.subprocess.PIPE,
                "stdout": asyncio.subprocess.PIPE,
                "stderr": asyncio.subprocess.PIPE,
                "env": env  # Pass environment variables to subprocess
            }

            # Add Windows-specific creation flags if on Windows
            if platform.system() == 'Windows':
                import subprocess
                # CREATE_NO_WINDOW flag for Windows
                kwargs["creationflags"] = subprocess.CREATE_NO_WINDOW if hasattr(subprocess, 'CREATE_NO_WINDOW') else 0

            self.process = await asyncio.create_subprocess_exec(
                sys.executable,
                "-m",
                "src.server",
                **kwargs
            )

            print(f"MCP server started with PID: {self.process.pid}")

            # Start a background task to read and log stderr
            asyncio.create_task(self._log_stderr())

            # Initialize the MCP connection
            await self._initialize()
        except NotImplementedError:
            raise RuntimeError(
                "Subprocess creation failed. On Windows, you may need to run with: "
                "python -m uvicorn app.main:app --loop asyncio"
            )

    async def _initialize(self):
        """Send initialization message to MCP server."""
        init_request = {
            "jsonrpc": "2.0",
            "id": self._next_id(),
            "method": "initialize",
            "params": {
                "protocolVersion": "2024-11-05",
                "capabilities": {},
                "clientInfo": {
                    "name": "nrg-enrollment-backend",
                    "version": "1.0.0"
                }
            }
        }

        await self._send_request(init_request)
        response = await self._read_response()

        if "error" in response:
            raise Exception(f"MCP initialization failed: {response['error']}")

        # Send initialized notification
        initialized_notification = {
            "jsonrpc": "2.0",
            "method": "notifications/initialized"
        }
        await self._send_request(initialized_notification)

    async def call_tool(self, tool_name: str, arguments: Dict[str, Any]) -> Dict[str, Any]:
        """
        Call an MCP tool.

        Args:
            tool_name: Name of the tool to call
            arguments: Tool arguments

        Returns:
            dict: Tool result
        """
        # Use lock to prevent concurrent requests from interfering
        async with self._lock:
            request = {
                "jsonrpc": "2.0",
                "id": self._next_id(),
                "method": "tools/call",
                "params": {
                    "name": tool_name,
                    "arguments": arguments
                }
            }

            print(f"[MCP] Calling tool: {tool_name} with args: {arguments}")
            print(f"[MCP] Sending request...")
            await self._send_request(request)
            print(f"[MCP] Request sent, waiting for response...")
            response = await self._read_response()
            print(f"[MCP] Response received: {response}")

        if "error" in response:
            error_msg = response["error"].get("message", "Unknown error")
            print(f"[MCP] Error in response: {error_msg}")
            return {
                "success": False,
                "error": error_msg,
                "error_code": "MCP_TOOL_ERROR"
            }

        # Extract result from response
        result = response.get("result", {})

        # Parse the text content if it's JSON
        if "content" in result and isinstance(result["content"], list):
            for content_item in result["content"]:
                if content_item.get("type") == "text":
                    text_content = content_item.get("text", "{}")
                    print(f"[MCP] Text content: {text_content[:200]}")
                    try:
                        return json.loads(text_content)
                    except json.JSONDecodeError as e:
                        print(f"[MCP] JSON decode error: {e}")
                        print(f"[MCP] Raw text: {text_content}")
                        return {"success": False, "error": f"Invalid JSON response: {str(e)}"}

        print(f"[MCP] Unexpected result format: {result}")
        return result

    async def _send_request(self, request: Dict[str, Any]):
        """Send a JSON-RPC request to the MCP server."""
        if not self.process or not self.process.stdin:
            raise RuntimeError("MCP server not started")

        request_json = json.dumps(request) + "\n"
        self.process.stdin.write(request_json.encode())
        await self.process.stdin.drain()

    async def _read_response(self) -> Dict[str, Any]:
        """Read a JSON-RPC response from the MCP server."""
        if not self.process or not self.process.stdout:
            raise RuntimeError("MCP server not started")

        try:
            # Add timeout to prevent hanging forever
            # Use longer timeout for first request (Firestore client initialization)
            line = await asyncio.wait_for(
                self.process.stdout.readline(),
                timeout=90.0  # 90 second timeout (allows for Firestore init)
            )
        except asyncio.TimeoutError:
            raise RuntimeError("MCP server response timeout (90s)")

        if not line:
            raise RuntimeError("MCP server closed connection")

        try:
            return json.loads(line.decode())
        except json.JSONDecodeError as e:
            raise RuntimeError(f"Invalid JSON from MCP server: {e}")

    def _next_id(self) -> int:
        """Get next request ID."""
        self.request_id += 1
        return self.request_id

    async def _log_stderr(self):
        """Log MCP server stderr output."""
        if not self.process or not self.process.stderr:
            return

        while True:
            try:
                line = await self.process.stderr.readline()
                if not line:
                    break
                error_msg = line.decode().strip()
                if error_msg:
                    print(f"[MCP ERROR] {error_msg}")
            except Exception:
                break

    async def stop(self):
        """Stop the MCP server subprocess."""
        if self.process:
            self.process.terminate()
            try:
                await asyncio.wait_for(self.process.wait(), timeout=5.0)
            except asyncio.TimeoutError:
                self.process.kill()
                await self.process.wait()

            print("MCP server stopped")

    async def __aenter__(self):
        """Context manager entry."""
        await self.start()
        return self

    async def __aexit__(self, exc_type, exc_val, exc_tb):
        """Context manager exit."""
        await self.stop()

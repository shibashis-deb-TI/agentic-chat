"""FastAPI application entry point."""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from contextlib import asynccontextmanager
import os
from pathlib import Path

from .config import settings
from .services import MCPClient, FirestoreService, AgentService
from .api import api_router, websocket_router, set_firestore_service, set_websocket_services


# Global service instances
mcp_client: MCPClient = None
firestore_service: FirestoreService = None
agent_service: AgentService = None


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan manager."""
    global mcp_client, firestore_service, agent_service

    # Startup
    print("Starting NRG Enrollment Backend...")

    # Initialize MCP client
    mcp_client = MCPClient(settings.MCP_SERVER_PATH)
    await mcp_client.start()
    print("MCP client started")

    # Initialize services
    firestore_service = FirestoreService(mcp_client)
    agent_service = AgentService(mcp_client, firestore_service)
    print("Services initialized")

    # Set service dependencies for routes
    set_firestore_service(firestore_service)
    set_websocket_services(agent_service, firestore_service)

    print("Backend ready!")

    yield

    # Shutdown
    print("Shutting down...")
    await mcp_client.stop()
    print("Shutdown complete")


# Create FastAPI app
app = FastAPI(
    title="NRG Enrollment API",
    version="1.0.0",
    lifespan=lifespan
)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(api_router)
app.include_router(websocket_router)


@app.get("/api")
async def root():
    """API root endpoint."""
    return {
        "service": "NRG Enrollment API",
        "version": "1.0.0",
        "status": "running"
    }


# Serve static files (web UI)
web_path = Path(__file__).parent.parent.parent / "web"
print(f"Looking for web files at: {web_path}")

if web_path.exists():
    print(f"Mounting static files from: {web_path}")

    # Serve index.html at root
    @app.get("/")
    async def serve_index():
        """Serve the main chat interface."""
        return FileResponse(str(web_path / "index.html"))

    # Mount static files for CSS, JS, etc.
    app.mount("/css", StaticFiles(directory=str(web_path / "css")), name="css")
    app.mount("/js", StaticFiles(directory=str(web_path / "js")), name="js")

    # Mount assets directory if it exists
    if (web_path / "assets").exists():
        app.mount("/assets", StaticFiles(directory=str(web_path / "assets")), name="assets")
else:
    print(f"WARNING: Web directory not found at {web_path}")


if __name__ == "__main__":
    import uvicorn
    import platform

    # On Windows, force asyncio event loop (not uvloop) for subprocess support
    loop_type = "asyncio" if platform.system() == "Windows" else "auto"

    uvicorn.run(
        "app.main:app",
        host=settings.HOST,
        port=settings.PORT,
        reload=settings.ENVIRONMENT == "development",
        loop=loop_type
    )

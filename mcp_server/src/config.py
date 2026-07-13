"""Configuration for MCP server."""

import os
from pathlib import Path

# Firestore configuration
FIRESTORE_PROJECT_ID = os.getenv("FIRESTORE_PROJECT_ID", "nrg-enrollment-demo")
GOOGLE_APPLICATION_CREDENTIALS = os.getenv("GOOGLE_APPLICATION_CREDENTIALS")

# Session configuration
SESSION_TTL_HOURS = 24
SESSION_COLLECTION = "enrollment_sessions"

# Server configuration
SERVER_NAME = "nrg-enrollment-mcp-server"
SERVER_VERSION = "1.0.0"

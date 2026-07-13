"""
Windows-specific startup script for the backend.
This ensures the correct event loop policy is set for subprocess support.
"""

import asyncio
import sys
import platform

# Set ProactorEventLoop on Windows before importing anything else
if platform.system() == 'Windows':
    # Set the event loop policy to use ProactorEventLoop
    asyncio.set_event_loop_policy(asyncio.WindowsProactorEventLoopPolicy())
    print("Set Windows ProactorEventLoop policy for subprocess support")

# Now import and run the app
import uvicorn
from app.config import settings

if __name__ == "__main__":
    uvicorn.run(
        "app.main:app",
        host=settings.HOST,
        port=settings.PORT,
        reload=False,  # Disable reload mode for Windows
        loop="asyncio"
    )

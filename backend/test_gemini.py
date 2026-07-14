#!/usr/bin/env python3
"""Quick test script to verify Gemini API is working."""

import os
import sys
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent))

try:
    from google import genai
    from dotenv import load_dotenv

    # Load environment variables
    load_dotenv()

    # Get API key
    api_key = os.getenv("GEMINI_API_KEY")

    if not api_key:
        print("❌ ERROR: GEMINI_API_KEY not found in .env file")
        print("\nPlease:")
        print("1. Copy .env.example to .env")
        print("2. Add your Gemini API key to .env")
        print("3. Get a free API key from: https://aistudio.google.com/")
        sys.exit(1)

    # Configure Gemini client
    client = genai.Client(api_key=api_key)

    print("✓ Gemini API key loaded")

    # List available models
    print("\n📋 Testing model access...")
    # Try Flash Lite which has separate quota
    model_name = "gemini-2.0-flash-lite-001"

    # Test a simple generation
    print(f"\n🧪 Testing Gemini API with {model_name}...")
    response = client.models.generate_content(
        model=model_name,
        contents="Say 'Hello from Gemini!' in one sentence."
    )

    if response.text:
        print(f"✓ Response: {response.text}")
    else:
        print("❌ No response text received")
        sys.exit(1)

    print("\n✅ Gemini API is working correctly!")
    print(f"\n📊 Model used: {model_name}")
    print("\nNext steps:")
    print("1. Set up Firestore credentials")
    print("2. Run: python3 check_firestore.py")
    print("3. Start the server: python3 -m uvicorn app.main:app --reload")

except ImportError as e:
    print(f"❌ ERROR: Missing dependency - {e}")
    print("\nPlease run: python3 -m pip install -r requirements.txt")
    sys.exit(1)
except Exception as e:
    print(f"❌ ERROR: {e}")
    print("\nPlease check:")
    print("1. Your GEMINI_API_KEY is valid")
    print("2. You have internet connection")
    print("3. The API key is enabled at https://aistudio.google.com/")
    sys.exit(1)

"""Check available Claude models."""

import anthropic
from dotenv import load_dotenv
import os

# Load environment variables
load_dotenv()

# Get API key
api_key = os.getenv("ANTHROPIC_API_KEY")

if not api_key:
    print("ERROR: ANTHROPIC_API_KEY not found in environment")
    exit(1)

print(f"Using API key: {api_key[:20]}...")

# Create client
client = anthropic.Anthropic(api_key=api_key)

# Try different model IDs
models_to_test = [
    "claude-3-5-sonnet-20241022",
    "claude-3-5-sonnet-20240620",
    "claude-3-5-sonnet-20250205",
    "claude-sonnet-4-6",
    "claude-opus-4-6",
    "claude-3-opus-20240229",
    "claude-3-sonnet-20240229",
    "claude-3-haiku-20240307",
]

print("\nTesting models...\n")

for model in models_to_test:
    try:
        response = client.messages.create(
            model=model,
            max_tokens=10,
            messages=[{"role": "user", "content": "Hi"}]
        )
        print(f"✅ {model} - WORKS")
    except anthropic.NotFoundError:
        print(f"❌ {model} - NOT FOUND")
    except Exception as e:
        print(f"⚠️  {model} - ERROR: {e}")

print("\nDone!")

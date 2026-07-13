"""Check Firestore enrollment_sessions collection."""

import os
from google.cloud import firestore
from datetime import datetime
import json

# Set credentials
os.environ['GOOGLE_APPLICATION_CREDENTIALS'] = '../firestore/service_account_key.json'

# Initialize Firestore client
db = firestore.Client(project='agentic-chat-2026')

# Get all sessions
print("=" * 80)
print("FIRESTORE - enrollment_sessions Collection")
print("=" * 80)

sessions_ref = db.collection('enrollment_sessions')
sessions = sessions_ref.stream()

count = 0
for session in sessions:
    count += 1
    data = session.to_dict()

    print(f"\n📄 Session {count}: {session.id}")
    print(f"   Created: {data.get('created_at')}")
    print(f"   Expires: {data.get('expires_at')}")
    print(f"   Last Updated: {data.get('last_updated')}")

    state = data.get('state', {})
    print(f"\n   State:")
    print(f"     - Language: {state.get('language')}")
    print(f"     - Current Step: {state.get('current_step')}")
    print(f"     - Customer Name: {state.get('customer_data', {}).get('name', 'Not set')}")
    print(f"     - Enrollment Complete: {state.get('enrollment_complete')}")

    history = data.get('conversation_history', [])
    print(f"\n   Conversation History ({len(history)} messages):")
    for i, msg in enumerate(history[-5:], 1):  # Show last 5 messages
        role = msg.get('role', 'unknown')
        content = msg.get('content', '')[:60]  # First 60 chars
        print(f"     {i}. [{role}]: {content}...")

    print("-" * 80)

if count == 0:
    print("\n❌ No sessions found in the database.")
else:
    print(f"\n✅ Found {count} session(s) in total.")

print("=" * 80)

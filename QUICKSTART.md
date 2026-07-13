# Quick Start Guide

Get the NRG Enrollment Agentic Chat running in 5 minutes!

## Prerequisites

- Python 3.9+
- Claude API key
- Google Cloud Project with Firestore

## Step 1: Set Up Firestore (5 minutes)

1. Go to [Google Cloud Console](https://console.cloud.google.com)
2. Create a new project or select existing one
3. Enable Firestore API:
   - Navigation menu → Firestore
   - Click "Create Database"
   - Select "Native Mode"
   - Choose a region
4. Create service account:
   - Navigation menu → IAM & Admin → Service Accounts
   - Create Service Account
   - Grant role: "Cloud Datastore User"
   - Create and download JSON key
5. Save the JSON key as `firestore/service_account_key.json`

## Step 2: Install Dependencies

```bash
# Install MCP server dependencies
cd mcp_server
pip install -r requirements.txt
cd ..

# Install backend dependencies
cd backend
pip install -r requirements.txt
cd ..
```

## Step 3: Configure Environment

```bash
# Copy environment template
cp backend/.env.example backend/.env

# Edit backend/.env with your values
```

**Required values in `.env`:**

```env
ANTHROPIC_API_KEY=sk-ant-your-actual-api-key-here
FIRESTORE_PROJECT_ID=your-gcp-project-id
GOOGLE_APPLICATION_CREDENTIALS=../firestore/service_account_key.json
```

## Step 4: Run the Application

```bash
cd backend
python -m app.main
```

You should see:
```
Starting NRG Enrollment Backend...
MCP server started with PID: xxxxx
MCP client started
Services initialized
Backend ready!
INFO:     Uvicorn running on http://0.0.0.0:8000
```

## Step 5: Test the Application

Open your browser to:
```
http://localhost:8000
```

### Try These Test Scenarios:

**Scenario 1: Successful Enrollment (Texas - PJM Market)**
1. Select "English"
2. Name: "John Doe"
3. Address: "123 Main St, Houston, TX 77002"
4. ✅ Address validates
5. ✅ NRG service available - electricity offered

**Scenario 2: Service Not Available (California)**
1. Select "English"
2. Name: "Jane Smith"
3. Address: "100 Market St, San Francisco, CA 94105"
4. ✅ Address validates
5. ❌ NRG not available - not in PJM market

**Scenario 3: Invalid Address**
1. Select "English"
2. Name: "Bob Johnson"
3. Address: "999 Fake St, Nowhere, TX 00000"
4. ❌ Address validation fails with suggestions

**Scenario 4: Spanish Language**
1. Select "Español"
2. Follow enrollment in Spanish

**Scenario 5: Session Resumption**
1. Start enrollment, complete step 2
2. Close browser tab
3. Reopen http://localhost:8000
4. ✅ Conversation resumes where you left off!

## Troubleshooting

### "Module mcp not found"
```bash
pip install mcp
```

### "Firestore connection error"
- Check `FIRESTORE_PROJECT_ID` matches your GCP project
- Verify service account key path is correct
- Ensure Firestore API is enabled

### "WebSocket connection failed"
- Backend server must be running
- Check http://localhost:8000/api/health

### "Claude API error"
- Verify `ANTHROPIC_API_KEY` is correct
- Check you have API credits

## What's Next?

- Read the full [README.md](README.md) for detailed documentation
- Explore the code in each component:
  - `mcp_server/` - MCP tools
  - `backend/` - FastAPI backend
  - `web/` - Chat UI
- Modify system prompts in `backend/app/utils/prompts.py`
- Add more mock addresses in `mcp_server/src/mocks/`
- Customize the UI in `web/css/styles.css`

## Project Structure Summary

```
Agentic-Chat/
├── backend/          # FastAPI server
│   ├── app/
│   │   ├── main.py   # Start here
│   │   ├── services/ # Agent, MCP client, Firestore
│   │   └── api/      # Routes & WebSocket
│   └── .env          # Your configuration
│
├── mcp_server/       # MCP tools
│   └── src/
│       ├── server.py # MCP server
│       ├── tools/    # 5 tools
│       └── mocks/    # Test data
│
└── web/              # Chat UI
    ├── index.html
    ├── css/
    └── js/
```

## Demo Video (Optional)

[Record a quick demo showing the enrollment flow]

## Support

Having issues? Check:
1. All dependencies installed: `pip list`
2. Environment variables set correctly in `.env`
3. Firestore service account key exists
4. Backend server logs for errors

## Success! 🎉

You now have a fully functional AI-powered enrollment system!

Next steps:
- Integrate real SmartyStreets API
- Connect to actual PJM market data
- Add authentication
- Deploy to production

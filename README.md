# NRG Electricity Enrollment - Agentic Chat

An intelligent conversational agent for electricity enrollment powered by Google Gemini AI and MCP (Model Context Protocol). This application guides customers through a 4-step enrollment process with address validation and service availability checks.

## Features

- **Conversational AI Agent**: Google Gemini-powered agent guides customers through enrollment
- **Multi-step Process**: Language selection, customer info collection, address validation, service check
- **MCP Tools**: Custom tools for address validation (SmartyStreets mock) and service availability (PJM market)
- **Session Persistence**: 24-hour session TTL with Firestore, customers can resume anytime
- **Real-time Chat**: WebSocket-based chat interface with typing indicators
- **Bilingual Support**: English and Spanish language options
- **Mock Services**: Full mock implementations for development and testing

## Architecture

```
[Browser] <--WebSocket--> [FastAPI Backend] <--stdio--> [MCP Server]
                                |                           |
                                v                           v
                          [Gemini API]                 [Firestore]
```

### Components

1. **MCP Server** (`mcp_server/`) - Python MCP server with 5 tools:
   - `validate_address` - Mock SmartyStreets validation
   - `check_service_availability` - Mock PJM market check
   - `save_session`, `get_session`, `update_session` - Firestore session management

2. **FastAPI Backend** (`backend/`) - REST API and WebSocket server:
   - Agent service orchestrating Gemini conversations
   - MCP client for tool communication
   - Session management via Firestore

3. **Web UI** (`web/`) - Modern chat interface:
   - HTML/CSS/JS chat interface
   - Session management with localStorage
   - WebSocket real-time communication

## Prerequisites

- Python 3.9+
- Google Gemini API key (free from [Google AI Studio](https://aistudio.google.com/))
- Google Cloud Project with Firestore enabled (free tier available)
- Service account key for Firestore

## Quick Setup

For detailed setup instructions, see [SETUP_GUIDE.md](./SETUP_GUIDE.md)

## Installation

### 1. Clone the repository

```bash
cd Agentic-Chat
```

### 2. Set up Firestore

1. Create a Google Cloud Project
2. Enable Firestore API
3. Create a service account with Firestore permissions
4. Download the service account key JSON file
5. Place it in `firestore/service_account_key.json`

### 3. Install MCP Server dependencies

```bash
cd mcp_server
pip install -r requirements.txt
cd ..
```

### 4. Install Backend dependencies

```bash
cd backend
pip install -r requirements.txt
cd ..
```

### 5. Configure environment variables

Create `backend/.env` from the example:

```bash
cp backend/.env backend/.env
```

Edit `backend/.env` with your credentials:

```env
ANTHROPIC_API_KEY=sk-ant-your-actual-api-key
GOOGLE_APPLICATION_CREDENTIALS=../firestore/service_account_key.json
FIRESTORE_PROJECT_ID=your-gcp-project-id
MCP_SERVER_PATH=../mcp_server/src/server.py
ENVIRONMENT=development
HOST=0.0.0.0
PORT=8000
CORS_ORIGINS=http://localhost:8000,http://127.0.0.1:8000
SESSION_TTL_HOURS=24
```

## Running the Application

### Start the Backend Server

```bash
cd backend
python -m app.main
```

Or with uvicorn directly:

```bash
cd backend
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

The server will:
1. Start the MCP server as a subprocess
2. Initialize Firestore connection
3. Start the FastAPI server
4. Serve the web UI at http://localhost:8000

### Access the Application

Open your browser to:
```
http://localhost:8000
```

## Usage

### Enrollment Flow

1. **Language Selection**
   - Welcome message appears
   - Select English or Spanish

2. **Customer Information**
   - Agent asks for your name
   - Agent asks for your complete address (street, city, state, ZIP)

3. **Address Validation**
   - Agent validates address using mock SmartyStreets
   - Confirms standardized address
   - Provides suggestions if address not found

4. **Service Availability Check**
   - Agent checks if NRG serves your location
   - Shows available services (electricity/gas)
   - Lists available product plans
   - If unavailable, explains why and provides alternatives

### Session Management

- Sessions are automatically created on first visit
- Session ID stored in browser localStorage
- Sessions expire after 24 hours
- Resume conversation anytime within 24 hours by returning to the page

### Mock Data

#### Valid Addresses (PJM Markets - NRG Available):

**Texas:**
- `123 Main St, Houston, TX 77002`
- `1234 Main Street, Houston, TX 77002`
- `100 Commerce St, Dallas, TX 75201`

**Pennsylvania:**
- `1234 Market St, Philadelphia, PA 19107`

**New Jersey:**
- `123 Broad St, Newark, NJ 07102`

**Maryland:**
- `100 Pratt St, Baltimore, MD 21201`

#### Valid Addresses (Non-PJM - NRG Not Available):

**California:**
- `100 Market St, San Francisco, CA 94105`

**Florida:**
- `1 Ocean Dr, Miami, FL 33139`

## Testing

### Test MCP Server Standalone

```bash
cd mcp_server
npx @modelcontextprotocol/inspector python -m src.server
```

This opens the MCP Inspector to test tools directly.

### Test API Endpoints

```bash
# Health check
curl http://localhost:8000/api/health

# Create session
curl -X POST http://localhost:8000/api/sessions

# Get session
curl http://localhost:8000/api/sessions/{session_id}
```

### Test WebSocket

Use browser DevTools console:

```javascript
const ws = new WebSocket('ws://localhost:8000/ws/{session-id}');
ws.onmessage = (e) => console.log(JSON.parse(e.data));
ws.send(JSON.stringify({content: 'Hello'}));
```

## Project Structure

```
Agentic-Chat/
├── backend/                    # FastAPI backend
│   ├── app/
│   │   ├── api/               # REST and WebSocket routes
│   │   ├── config/            # Settings and configuration
│   │   ├── models/            # Pydantic models
│   │   ├── services/          # Business logic
│   │   │   ├── agent_service.py      # Claude orchestration
│   │   │   ├── mcp_client.py         # MCP communication
│   │   │   └── firestore_service.py  # Session management
│   │   ├── utils/             # Utilities (prompts)
│   │   └── main.py            # FastAPI app
│   ├── requirements.txt
│   └── .env.example
│
├── mcp_server/                # MCP Tools Server
│   ├── src/
│   │   ├── tools/             # MCP tool implementations
│   │   ├── mocks/             # Mock data
│   │   ├── server.py          # MCP server
│   │   └── config.py
│   └── requirements.txt
│
├── web/                       # Frontend UI
│   ├── index.html
│   ├── css/styles.css
│   └── js/
│       ├── chat.js
│       └── session.js
│
├── firestore/                 # Firestore configuration
│   ├── firestore_rules.json
│   └── service_account_key.json.example
│
└── README.md
```

## API Reference

### REST Endpoints

#### POST /api/sessions
Create a new enrollment session.

**Response:**
```json
{
  "session_id": "uuid",
  "created_at": "2026-07-09T...",
  "expires_at": "2026-07-10T..."
}
```

#### GET /api/sessions/{session_id}
Retrieve session details.

**Response:**
```json
{
  "success": true,
  "session_data": {
    "session_id": "uuid",
    "state": {...},
    "conversation_history": [...]
  }
}
```

### WebSocket Endpoint

#### WS /ws/{session_id}
Real-time chat connection.

**Send:**
```json
{
  "content": "User message"
}
```

**Receive:**
```json
{
  "type": "message",
  "content": "Agent response",
  "current_step": 2,
  "timestamp": "..."
}
```

## MCP Tools

### validate_address

**Input:**
```json
{
  "street": "123 Main St",
  "city": "Houston",
  "state": "TX",
  "zip_code": "77002"
}
```

**Output:**
```json
{
  "success": true,
  "validated_address": {
    "street": "123 Main St",
    "city": "Houston",
    "state": "TX",
    "zip_code": "77002",
    "zip4": "1234",
    "county": "Harris"
  }
}
```

### check_service_availability

**Input:**
```json
{
  "validated_address": {...}
}
```

**Output:**
```json
{
  "success": true,
  "services_available": {
    "electricity": true,
    "gas": false
  },
  "nrg_eligibility": {
    "can_enroll": true,
    "products_available": [...]
  }
}
```

## Troubleshooting

### MCP Server Not Starting
- Check Python path in `MCP_SERVER_PATH`
- Verify `mcp` package is installed: `pip install mcp`
- Check logs in console output

### Firestore Connection Errors
- Verify service account key path is correct
- Check Firestore API is enabled in GCP
- Verify project ID matches

### WebSocket Connection Failed
- Ensure backend server is running
- Check CORS_ORIGINS includes your frontend URL
- Verify session ID is valid

### Claude API Errors
- Verify ANTHROPIC_API_KEY is set correctly
- Check API key has sufficient credits
- Review rate limits

## Development

### Adding New MCP Tools

1. Create tool in `mcp_server/src/tools/`
2. Add to `TOOLS` list in `tools/__init__.py`
3. Add tool definition to `agent_service.py`

### Modifying System Prompts

Edit `backend/app/utils/prompts.py` to customize agent behavior.

### Adding Languages

1. Add language to prompts.py (e.g., `get_french_prompt`)
2. Update language selection logic in agent
3. Add UI language toggle

## Production Deployment

### Environment

1. Set `ENVIRONMENT=production` in `.env`
2. Use production Firestore project
3. Configure proper CORS_ORIGINS
4. Use HTTPS for WebSocket (wss://)

### Scaling

- Deploy backend with Gunicorn/Uvicorn workers
- Use managed Firestore for auto-scaling
- Consider serverless (AWS Lambda, Cloud Run)
- Cache session data with Redis if needed

## License

[Your License Here]

## Support

For issues and questions:
- GitHub Issues: [repository-url]
- Email: [support-email]

## Acknowledgments

- Claude AI by Anthropic
- MCP (Model Context Protocol)
- FastAPI framework
- Google Cloud Firestore

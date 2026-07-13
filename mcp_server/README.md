# NRG Enrollment MCP Server

MCP (Model Context Protocol) server providing tools for the NRG electricity enrollment system.

## Tools Provided

### 1. validate_address
Validates customer addresses using SmartyStreets-like mock data.
- **Input**: street, city, state, zip_code
- **Output**: Validated address with metadata or validation errors

### 2. check_service_availability
Checks if NRG provides electricity/gas service at a location.
- **Input**: validated_address object
- **Output**: Service availability, market info, NRG products

### 3. save_session
Creates a new enrollment session in Firestore with 24hr TTL.
- **Input**: session_id, session_data
- **Output**: Success confirmation

### 4. get_session
Retrieves an existing session from Firestore.
- **Input**: session_id
- **Output**: Complete session state

### 5. update_session
Updates an existing session in Firestore.
- **Input**: session_id, updates
- **Output**: Update confirmation

## Installation

```bash
cd mcp_server
pip install -r requirements.txt
```

## Running the Server

```bash
python -m src.server
```

## Testing with MCP Inspector

```bash
npx @modelcontextprotocol/inspector python -m src.server
```

## Environment Variables

- `FIRESTORE_PROJECT_ID`: Your GCP project ID
- `GOOGLE_APPLICATION_CREDENTIALS`: Path to service account JSON key

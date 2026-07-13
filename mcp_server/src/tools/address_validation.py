"""Address validation tool using SmartyStreets mock data."""

from ..mocks import validate_address_mock


async def validate_address(street: str, city: str, state: str, zip_code: str) -> dict:
    """
    Validates a customer's address using SmartyStreets-like validation.

    Args:
        street: Street address
        city: City name
        state: State abbreviation (e.g., TX, CA)
        zip_code: ZIP code

    Returns:
        dict: Validation result with standardized address or error
    """
    try:
        result = validate_address_mock(street, city, state, zip_code)
        return result
    except Exception as e:
        return {
            "success": False,
            "error": f"Address validation failed: {str(e)}",
            "error_code": "VALIDATION_ERROR"
        }


# Tool definition for MCP
VALIDATE_ADDRESS_TOOL = {
    "name": "validate_address",
    "description": "Validates a customer's address using SmartyStreets-like validation. Returns standardized address and validation metadata, or error with suggestions if address cannot be validated.",
    "inputSchema": {
        "type": "object",
        "properties": {
            "street": {
                "type": "string",
                "description": "Street address (e.g., '123 Main St')"
            },
            "city": {
                "type": "string",
                "description": "City name (e.g., 'Houston')"
            },
            "state": {
                "type": "string",
                "description": "State abbreviation (e.g., 'TX', 'CA')"
            },
            "zip_code": {
                "type": "string",
                "description": "ZIP code (e.g., '77002')"
            }
        },
        "required": ["street", "city", "state", "zip_code"]
    }
}

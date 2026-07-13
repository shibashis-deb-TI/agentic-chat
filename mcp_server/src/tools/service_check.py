"""Service availability check tool using PJM market mock data."""

from ..mocks import check_service_availability_mock


async def check_service_availability(validated_address: dict) -> dict:
    """
    Checks if NRG provides electricity or gas service at a validated address.

    Args:
        validated_address: The validated address object from validate_address tool

    Returns:
        dict: Service availability information including market, utilities, and NRG products
    """
    try:
        result = check_service_availability_mock(validated_address)
        return result
    except Exception as e:
        return {
            "success": False,
            "error": f"Service availability check failed: {str(e)}",
            "error_code": "SERVICE_CHECK_ERROR"
        }


# Tool definition for MCP
CHECK_SERVICE_AVAILABILITY_TOOL = {
    "name": "check_service_availability",
    "description": "Checks if NRG provides electricity or gas service at a validated address in the PJM market. Returns service availability, market information, utility details, and available NRG products.",
    "inputSchema": {
        "type": "object",
        "properties": {
            "validated_address": {
                "type": "object",
                "description": "The validated address object returned from validate_address tool",
                "properties": {
                    "street": {"type": "string"},
                    "city": {"type": "string"},
                    "state": {"type": "string"},
                    "zip_code": {"type": "string"},
                    "county": {"type": "string"},
                    "latitude": {"type": "number"},
                    "longitude": {"type": "number"}
                },
                "required": ["street", "city", "state", "zip_code"]
            }
        },
        "required": ["validated_address"]
    }
}

"""Mock data modules for MCP server tools."""

from .smartystreets_data import validate_address_mock
from .pjm_market_data import check_service_availability_mock

__all__ = [
    "validate_address_mock",
    "check_service_availability_mock"
]

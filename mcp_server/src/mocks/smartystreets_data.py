"""
Mock data for SmartyStreets address validation.
Provides realistic validation responses for testing.
"""

# Mock validated addresses for PJM market areas
MOCK_ADDRESSES = {
    # Houston, TX - PJM market
    ("123 main st", "houston", "tx", "77002"): {
        "success": True,
        "validated_address": {
            "street": "123 Main St",
            "city": "Houston",
            "state": "TX",
            "zip_code": "77002",
            "zip4": "1234",
            "county": "Harris",
            "latitude": 29.7604,
            "longitude": -95.3698
        },
        "validation_metadata": {
            "dpv_match": "Y",
            "dpv_footnotes": "AABB",
            "active": "Y",
            "footnotes": "L#"
        }
    },
    ("1234 main street", "houston", "tx", "77002"): {
        "success": True,
        "validated_address": {
            "street": "1234 Main St",
            "city": "Houston",
            "state": "TX",
            "zip_code": "77002",
            "zip4": "5678",
            "county": "Harris",
            "latitude": 29.7605,
            "longitude": -95.3700
        },
        "validation_metadata": {
            "dpv_match": "Y",
            "dpv_footnotes": "AABB",
            "active": "Y"
        }
    },
    ("500 main st", "houston", "tx", "77002"): {
        "success": True,
        "validated_address": {
            "street": "500 Main St",
            "city": "Houston",
            "state": "TX",
            "zip_code": "77002",
            "zip4": "1111",
            "county": "Harris",
            "latitude": 29.7600,
            "longitude": -95.3690
        },
        "validation_metadata": {
            "dpv_match": "Y",
            "dpv_footnotes": "AABB",
            "active": "Y"
        }
    },
    # Dallas, TX
    ("100 commerce st", "dallas", "tx", "75201"): {
        "success": True,
        "validated_address": {
            "street": "100 Commerce St",
            "city": "Dallas",
            "state": "TX",
            "zip_code": "75201",
            "zip4": "2222",
            "county": "Dallas",
            "latitude": 32.7767,
            "longitude": -96.7970
        },
        "validation_metadata": {
            "dpv_match": "Y",
            "dpv_footnotes": "AABB",
            "active": "Y"
        }
    },
    # Philadelphia, PA - PJM market
    ("1234 market st", "philadelphia", "pa", "19107"): {
        "success": True,
        "validated_address": {
            "street": "1234 Market St",
            "city": "Philadelphia",
            "state": "PA",
            "zip_code": "19107",
            "zip4": "3333",
            "county": "Philadelphia",
            "latitude": 39.9526,
            "longitude": -75.1652
        },
        "validation_metadata": {
            "dpv_match": "Y",
            "dpv_footnotes": "AABB",
            "active": "Y"
        }
    },
    # Newark, NJ - PJM market
    ("123 broad st", "newark", "nj", "07102"): {
        "success": True,
        "validated_address": {
            "street": "123 Broad St",
            "city": "Newark",
            "state": "NJ",
            "zip_code": "07102",
            "zip4": "4444",
            "county": "Essex",
            "latitude": 40.7357,
            "longitude": -74.1724
        },
        "validation_metadata": {
            "dpv_match": "Y",
            "dpv_footnotes": "AABB",
            "active": "Y"
        }
    },
    # Baltimore, MD - PJM market
    ("100 pratt st", "baltimore", "md", "21201"): {
        "success": True,
        "validated_address": {
            "street": "100 Pratt St",
            "city": "Baltimore",
            "state": "MD",
            "zip_code": "21201",
            "zip4": "5555",
            "county": "Baltimore City",
            "latitude": 39.2904,
            "longitude": -76.6122
        },
        "validation_metadata": {
            "dpv_match": "Y",
            "dpv_footnotes": "AABB",
            "active": "Y"
        }
    },
    # California (non-PJM) - for negative testing
    ("100 market st", "san francisco", "ca", "94105"): {
        "success": True,
        "validated_address": {
            "street": "100 Market St",
            "city": "San Francisco",
            "state": "CA",
            "zip_code": "94105",
            "zip4": "6666",
            "county": "San Francisco",
            "latitude": 37.7749,
            "longitude": -122.4194
        },
        "validation_metadata": {
            "dpv_match": "Y",
            "dpv_footnotes": "AABB",
            "active": "Y"
        }
    },
    # Florida (non-PJM) - for negative testing
    ("1 ocean dr", "miami", "fl", "33139"): {
        "success": True,
        "validated_address": {
            "street": "1 Ocean Dr",
            "city": "Miami",
            "state": "FL",
            "zip_code": "33139",
            "zip4": "7777",
            "county": "Miami-Dade",
            "latitude": 25.7617,
            "longitude": -80.1918
        },
        "validation_metadata": {
            "dpv_match": "Y",
            "dpv_footnotes": "AABB",
            "active": "Y"
        }
    }
}


def normalize_address_input(street: str, city: str, state: str, zip_code: str) -> tuple:
    """Normalize address input for lookup."""
    return (
        street.lower().strip(),
        city.lower().strip(),
        state.lower().strip(),
        zip_code.strip()
    )


def validate_address_mock(street: str, city: str, state: str, zip_code: str) -> dict:
    """
    Mock address validation function.
    Returns validated address if found in mock data, otherwise returns error with suggestions.
    """
    normalized = normalize_address_input(street, city, state, zip_code)

    # Check if exact match exists
    if normalized in MOCK_ADDRESSES:
        return MOCK_ADDRESSES[normalized]

    # Check for partial matches to provide suggestions
    suggestions = []
    for key, value in MOCK_ADDRESSES.items():
        addr_street, addr_city, addr_state, addr_zip = key

        # Same city and state
        if addr_city == normalized[1] and addr_state == normalized[2]:
            suggestions.append(value["validated_address"])
            if len(suggestions) >= 3:  # Limit to 3 suggestions
                break

    if suggestions:
        return {
            "success": False,
            "error": "Address not found in our system",
            "error_code": "ADDRESS_NOT_FOUND",
            "suggestions": suggestions,
            "message": "We couldn't find an exact match. Did you mean one of these addresses?"
        }

    # No suggestions available
    return {
        "success": False,
        "error": "Address could not be validated",
        "error_code": "VALIDATION_FAILED",
        "message": "Please verify the address details and try again. Make sure to include street, city, state, and ZIP code."
    }

"""
Mock data for PJM market service availability checks.
Determines if NRG provides electricity or gas service based on location.
"""

# PJM market states and their service availability
PJM_STATES = {
    "TX": {
        "in_pjm": True,
        "market_name": "ERCOT (Texas)",
        "nrg_serves": True,
        "services": {
            "electricity": True,
            "gas": False
        },
        "utility_info": {
            "electric_utility": "CenterPoint Energy",
            "gas_utility": None
        },
        "products": [
            {
                "name": "NRG Home Power",
                "type": "residential",
                "features": ["Fixed rate", "12-month contract", "100% renewable option"]
            },
            {
                "name": "NRG Business Power",
                "type": "commercial",
                "features": ["Flexible terms", "Demand management", "Green energy options"]
            }
        ]
    },
    "PA": {
        "in_pjm": True,
        "market_name": "PJM Interconnection",
        "nrg_serves": True,
        "services": {
            "electricity": True,
            "gas": True
        },
        "utility_info": {
            "electric_utility": "PECO",
            "gas_utility": "PECO"
        },
        "products": [
            {
                "name": "NRG Home Power",
                "type": "residential",
                "features": ["Competitive rates", "Flexible terms", "24/7 customer support"]
            },
            {
                "name": "NRG Home Gas",
                "type": "residential",
                "features": ["Fixed rate options", "No enrollment fees"]
            },
            {
                "name": "NRG Business Solutions",
                "type": "commercial",
                "features": ["Custom pricing", "Energy management tools"]
            }
        ]
    },
    "NJ": {
        "in_pjm": True,
        "market_name": "PJM Interconnection",
        "nrg_serves": True,
        "services": {
            "electricity": True,
            "gas": True
        },
        "utility_info": {
            "electric_utility": "PSE&G",
            "gas_utility": "PSE&G"
        },
        "products": [
            {
                "name": "NRG Home Energy",
                "type": "residential",
                "features": ["Dual fuel discounts", "Fixed rate plans", "Green energy available"]
            },
            {
                "name": "NRG Business Energy",
                "type": "commercial",
                "features": ["Volume discounts", "Budget billing", "Energy analytics"]
            }
        ]
    },
    "MD": {
        "in_pjm": True,
        "market_name": "PJM Interconnection",
        "nrg_serves": True,
        "services": {
            "electricity": True,
            "gas": False
        },
        "utility_info": {
            "electric_utility": "BGE",
            "gas_utility": None
        },
        "products": [
            {
                "name": "NRG Home Power",
                "type": "residential",
                "features": ["Competitive rates", "12-month plans", "Renewable options"]
            }
        ]
    },
    "DE": {
        "in_pjm": True,
        "market_name": "PJM Interconnection",
        "nrg_serves": True,
        "services": {
            "electricity": True,
            "gas": False
        },
        "utility_info": {
            "electric_utility": "Delmarva Power",
            "gas_utility": None
        },
        "products": [
            {
                "name": "NRG Home Power",
                "type": "residential",
                "features": ["Fixed rate plans", "No hidden fees"]
            }
        ]
    },
    "IL": {
        "in_pjm": False,
        "market_name": "MISO/ComEd",
        "nrg_serves": False,
        "services": {
            "electricity": False,
            "gas": False
        },
        "utility_info": {
            "electric_utility": "ComEd",
            "gas_utility": "Peoples Gas"
        },
        "products": []
    },
    "CA": {
        "in_pjm": False,
        "market_name": "CAISO",
        "nrg_serves": False,
        "services": {
            "electricity": False,
            "gas": False
        },
        "utility_info": {
            "electric_utility": "PG&E",
            "gas_utility": "PG&E"
        },
        "products": []
    },
    "FL": {
        "in_pjm": False,
        "market_name": "Non-deregulated",
        "nrg_serves": False,
        "services": {
            "electricity": False,
            "gas": False
        },
        "utility_info": {
            "electric_utility": "FPL",
            "gas_utility": "Peoples Gas"
        },
        "products": []
    },
    "NY": {
        "in_pjm": False,
        "market_name": "NYISO",
        "nrg_serves": False,
        "services": {
            "electricity": False,
            "gas": False
        },
        "utility_info": {
            "electric_utility": "Con Edison",
            "gas_utility": "Con Edison"
        },
        "products": []
    }
}


def check_service_availability_mock(validated_address: dict) -> dict:
    """
    Mock function to check if NRG provides service at a given address.
    Based on state and market information.
    """
    state = validated_address.get("state", "").upper()

    # Check if we have data for this state
    if state not in PJM_STATES:
        return {
            "success": True,
            "services_available": {
                "electricity": False,
                "gas": False
            },
            "market": "Unknown",
            "in_pjm_market": False,
            "utility_info": {
                "electric_utility": "Unknown",
                "gas_utility": None
            },
            "nrg_eligibility": {
                "can_enroll": False,
                "reason": "We don't have service information for this state",
                "products_available": []
            },
            "address_details": {
                "street": validated_address.get("street"),
                "city": validated_address.get("city"),
                "state": state,
                "zip_code": validated_address.get("zip_code")
            }
        }

    market_data = PJM_STATES[state]

    if market_data["nrg_serves"]:
        return {
            "success": True,
            "services_available": market_data["services"],
            "market": market_data["market_name"],
            "in_pjm_market": market_data["in_pjm"],
            "utility_info": market_data["utility_info"],
            "nrg_eligibility": {
                "can_enroll": True,
                "reason": f"NRG provides service in {market_data['market_name']}",
                "products_available": market_data["products"]
            },
            "address_details": {
                "street": validated_address.get("street"),
                "city": validated_address.get("city"),
                "state": state,
                "zip_code": validated_address.get("zip_code"),
                "county": validated_address.get("county")
            },
            "next_steps": [
                "Select a product plan",
                "Review terms and pricing",
                "Complete enrollment form",
                "Set up billing and payment"
            ]
        }
    else:
        return {
            "success": True,
            "services_available": market_data["services"],
            "market": market_data["market_name"],
            "in_pjm_market": market_data["in_pjm"],
            "utility_info": market_data["utility_info"],
            "nrg_eligibility": {
                "can_enroll": False,
                "reason": f"NRG does not currently serve the {market_data['market_name']} market",
                "products_available": []
            },
            "address_details": {
                "street": validated_address.get("street"),
                "city": validated_address.get("city"),
                "state": state,
                "zip_code": validated_address.get("zip_code")
            },
            "alternative_options": {
                "message": "We'd love to serve you in the future!",
                "actions": [
                    "Contact your local utility for service",
                    "Sign up for notifications when NRG expands to your area"
                ]
            }
        }

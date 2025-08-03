# helvetia_wert/core/fee_model.py
"""
Fee and tax calculation module for Helvetia Wert.
Handles canton-specific tax calculations and our service fees.
"""

from data.kanton_data import get_tax_rates


def calculate_fees_and_taxes(
    releasable_equity: float,
    property_value: float,
    value_gain: float,
    canton_code: str,
    scenario: str = "default"
) -> dict:
    """
    Calculate fees and taxes based on scenario and canton.
    Pure cost specialist - receives releasable_equity and value_gain as parameters.

    Args:
        releasable_equity (float): Amount of equity being released
        property_value (float): Total property value
        value_gain (float): Property value gain (current_value - original_purchase_price)
        canton_code (str): 2-letter canton code
        scenario (str): "default", "cash_out", or "gift"

    Returns:
        dict: Dictionary with all calculated fees and taxes
    """
    # Get canton-specific tax rates
    tax_rates = get_tax_rates(canton_code)

    # Calculate our service fee (always applies)
    service_fee = releasable_equity * tax_rates["service_fee_rate"]

    # Calculate scenario-specific taxes
    if scenario in ["default", "cash_out"]:
        # Standard scenario: real estate gains tax on the GAIN + transfer tax on property value
        real_estate_gains_tax = value_gain * tax_rates["real_estate_gains_tax"]
        transfer_tax = property_value * tax_rates["transfer_tax"]
        gift_tax = 0.0

    elif scenario == "gift":
        # Gift scenario: only gift tax applies
        real_estate_gains_tax = 0.0
        transfer_tax = 0.0
        gift_tax = releasable_equity * tax_rates["gift_tax_children"]

    else:
        # Unknown scenario, use default
        real_estate_gains_tax = value_gain * tax_rates["real_estate_gains_tax"]
        transfer_tax = property_value * tax_rates["transfer_tax"]
        gift_tax = 0.0

    # Calculate totals
    total_taxes = real_estate_gains_tax + transfer_tax + gift_tax
    total_fees = service_fee + total_taxes
    net_release = releasable_equity - total_fees

    return {
        "releasable_equity": releasable_equity,
        "service_fee": service_fee,
        "real_estate_gains_tax": real_estate_gains_tax,
        "transfer_tax": transfer_tax,
        "gift_tax": gift_tax,
        "total_taxes": total_taxes,
        "total_fees": total_fees,
        "net_release": net_release,
        "scenario": scenario,
        "canton_code": canton_code,
        "tax_rates": tax_rates,
        "value_gain": value_gain
    }


def calculate_scenario_comparison(
    releasable_equity: float,
    property_value: float,
    value_gain: float,
    canton_code: str
) -> dict:
    """
    Calculate fees and taxes for different scenarios.

    Args:
        releasable_equity (float): Amount of equity being released
        property_value (float): Total property value
        value_gain (float): Property value gain
        canton_code (str): 2-letter canton code

    Returns:
        dict: Results for different scenarios
    """
    scenarios = {}

    # Cash out scenario
    scenarios["cash_out"] = calculate_fees_and_taxes(
        releasable_equity, property_value, value_gain, canton_code, "cash_out"
    )

    # Gift scenario
    scenarios["gift"] = calculate_fees_and_taxes(
        releasable_equity, property_value, value_gain, canton_code, "gift"
    )

    return scenarios


def get_fee_breakdown_display(fee_data: dict) -> dict:
    """
    Format fee data for display in the UI.

    Args:
        fee_data (dict): Result from calculate_fees_and_taxes

    Returns:
        dict: Formatted data for UI display
    """
    return {
        "gross_equity": fee_data["releasable_equity"],
        "service_fee": fee_data["service_fee"],
        "real_estate_gains_tax": fee_data["real_estate_gains_tax"],
        "transfer_tax": fee_data["transfer_tax"],
        "gift_tax": fee_data["gift_tax"],
        "total_fees": fee_data["total_fees"],
        "net_release": fee_data["net_release"],
        "scenario": fee_data["scenario"],
        "canton_code": fee_data["canton_code"],
        "value_gain": fee_data["value_gain"]
    }

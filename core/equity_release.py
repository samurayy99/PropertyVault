# helvetia_wert/core/equity_release.py
"""
Core equity release calculation module for Helvetia Wert.
Integrates SNB data with fee calculations for comprehensive analysis.
"""

from core.fee_model import calculate_fees_and_taxes

# Central LTV constant - only this module defines releasable equity
MAX_LTV_RATIO = 0.8  # 80% Loan-to-Value is standard in Switzerland


def calculate_releasable_equity(property_value: float, mortgage: float) -> float:
    """
    Calculate the maximum releasable equity based on LTV rules.

    Args:
        property_value (float): Current property value (CHF)
        mortgage (float): Outstanding mortgage (CHF)

    Returns:
        float: Maximum releasable equity (CHF)
    """
    if property_value <= 0 or mortgage < 0:
        return 0.0

    max_loan = property_value * MAX_LTV_RATIO
    releasable_equity = max(0.0, max_loan - mortgage)

    return releasable_equity


def calculate_equity_release(
    property_value: float,
    mortgage: float,
    canton_code: str = "ZH"
) -> dict:
    """
    Calculate equity release with comprehensive fee and tax analysis.

    Args:
        property_value (float): Current property value (CHF)
        mortgage (float): Outstanding mortgage (CHF)
        canton_code (str): 2-letter canton code

    Returns:
        dict: Comprehensive equity release analysis
    """
    # Calculate releasable equity using centralized LTV logic
    releasable_equity = calculate_releasable_equity(property_value, mortgage)

    # Calculate key metrics
    equity_ratio = (property_value - mortgage) / \
        property_value if property_value > 0 else 0
    max_loan = property_value * MAX_LTV_RATIO

    # Build comprehensive result
    result = {
        # Property metrics
        "property_value": property_value,
        "mortgage": mortgage,
        "equity_ratio": equity_ratio,
        "max_ltv_ratio": MAX_LTV_RATIO,
        "max_loan": max_loan,

        # Releasable equity
        "releasable_equity": releasable_equity,

        # Canton info
        "canton_code": canton_code,
    }

    return result


def calculate_equity_release_with_snb(
    original_purchase_price: float,
    value_multiplier: float,
    mortgage: float,
    canton_code: str = "ZH"
) -> dict:
    """
    Calculate equity release using SNB value development data.

    Args:
        original_purchase_price (float): Original purchase price
        value_multiplier (float): SNB value development multiplier
        mortgage (float): Outstanding mortgage
        canton_code (str): 2-letter canton code

    Returns:
        dict: Equity release analysis with SNB data
    """
    # Calculate current property value using SNB data
    current_property_value = original_purchase_price * value_multiplier
    value_gain = current_property_value - original_purchase_price

    # Get base equity release calculation
    base_result = calculate_equity_release(
        current_property_value, mortgage, canton_code)

    # Add SNB-specific data
    base_result.update({
        "original_purchase_price": original_purchase_price,
        "value_multiplier": value_multiplier,
        "value_development_percent": (value_multiplier - 1) * 100,
        "value_gain": value_gain
    })

    return base_result


def get_equity_release_summary(result: dict) -> dict:
    """
    Get a summary of equity release results for display.

    Args:
        result (dict): Result from calculate_equity_release

    Returns:
        dict: Summary for UI display
    """
    return {
        "property_value": result["property_value"],
        "mortgage": result["mortgage"],
        "releasable_equity": result["releasable_equity"],
        "max_loan": result["max_loan"],
        "equity_ratio": result["equity_ratio"],
        "canton_code": result["canton_code"]
    }

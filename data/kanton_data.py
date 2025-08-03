# helvetia_wert/data/kanton_data.py
"""
Swiss canton data module for the Helvetia Wert project.
Provides key tax parameters for each canton based on 2025 estimates for private individuals.
NOTE: All tax values are illustrative estimates for a typical scenario (e.g., medium
holding period) and are not legally binding. Consult local tax authorities for exact figures.
"""

KANTON_DATA = {
    # Data based on Perplexity's research for 2025 estimates
    # Keys: real_estate_gains_tax, transfer_tax, gift_tax_children, service_fee_rate (our fee)
    "AG": {"name": "Aargau", "real_estate_gains_tax": 0.25, "transfer_tax": 0.00, "gift_tax_children": 0.00},
    "AI": {"name": "Appenzell I.", "real_estate_gains_tax": 0.10, "transfer_tax": 0.01, "gift_tax_children": 0.01},
    "AR": {"name": "Appenzell A.", "real_estate_gains_tax": 0.20, "transfer_tax": 0.02, "gift_tax_children": 0.00},
    "BE": {"name": "Bern", "real_estate_gains_tax": 0.24, "transfer_tax": 0.018, "gift_tax_children": 0.00},
    "BL": {"name": "Basel-Landschaft", "real_estate_gains_tax": 0.213, "transfer_tax": 0.025, "gift_tax_children": 0.00},
    "BS": {"name": "Basel-Stadt", "real_estate_gains_tax": 0.35, "transfer_tax": 0.03, "gift_tax_children": 0.00},
    "FR": {"name": "Freiburg", "real_estate_gains_tax": 0.16, "transfer_tax": 0.015, "gift_tax_children": 0.00},
    "GE": {"name": "Genf", "real_estate_gains_tax": 0.50, "transfer_tax": 0.03, "gift_tax_children": 0.00},
    "GL": {"name": "Glarus", "real_estate_gains_tax": 0.14, "transfer_tax": 0.00, "gift_tax_children": 0.00},
    "GR": {"name": "Graubünden", "real_estate_gains_tax": 0.13, "transfer_tax": 0.02, "gift_tax_children": 0.10},
    "JU": {"name": "Jura", "real_estate_gains_tax": 0.18, "transfer_tax": 0.021, "gift_tax_children": 0.01},
    "LU": {"name": "Luzern", "real_estate_gains_tax": 0.12, "transfer_tax": 0.015, "gift_tax_children": 0.00},
    "NE": {"name": "Neuenburg", "real_estate_gains_tax": 0.13, "transfer_tax": 0.033, "gift_tax_children": 0.00},
    "NW": {"name": "Nidwalden", "real_estate_gains_tax": 0.12, "transfer_tax": 0.01, "gift_tax_children": 0.00},
    "OW": {"name": "Obwalden", "real_estate_gains_tax": 0.12, "transfer_tax": 0.015, "gift_tax_children": 0.00},
    "SG": {"name": "St. Gallen", "real_estate_gains_tax": 0.16, "transfer_tax": 0.01, "gift_tax_children": 0.00},
    "SH": {"name": "Schaffhausen", "real_estate_gains_tax": 0.12, "transfer_tax": 0.00, "gift_tax_children": 0.00},
    "SO": {"name": "Solothurn", "real_estate_gains_tax": 0.22, "transfer_tax": 0.022, "gift_tax_children": 0.00},
    "SZ": {"name": "Schwyz", "real_estate_gains_tax": 0.24, "transfer_tax": 0.00, "gift_tax_children": 0.00},
    "TG": {"name": "Thurgau", "real_estate_gains_tax": 0.10, "transfer_tax": 0.01, "gift_tax_children": 0.00},
    "TI": {"name": "Tessin", "real_estate_gains_tax": 0.19, "transfer_tax": 0.013, "gift_tax_children": 0.00},
    "UR": {"name": "Uri", "real_estate_gains_tax": 0.12, "transfer_tax": 0.00, "gift_tax_children": 0.00},
    "VD": {"name": "Waadt", "real_estate_gains_tax": 0.31, "transfer_tax": 0.022, "gift_tax_children": 0.00},
    "VS": {"name": "Wallis", "real_estate_gains_tax": 0.16, "transfer_tax": 0.015, "gift_tax_children": 0.00},
    "ZG": {"name": "Zug", "real_estate_gains_tax": 0.12, "transfer_tax": 0.00, "gift_tax_children": 0.00},
    "ZH": {"name": "Zürich", "real_estate_gains_tax": 0.40, "transfer_tax": 0.00, "gift_tax_children": 0.00},
}

# Our business-defined fee for structuring the equity release, as a placeholder
DEFAULT_SERVICE_FEE_RATE = 0.015  # 1.5%


def get_canton_data(canton_code: str) -> dict:
    """
    Get tax data for a specific canton.

    Args:
        canton_code (str): 2-letter canton code (e.g., "ZH")

    Returns:
        dict: Canton tax data or default values if canton not found
    """
    return KANTON_DATA.get(canton_code, {
        "name": f"Unknown ({canton_code})",
        "real_estate_gains_tax": 0.20,  # Default fallback
        "transfer_tax": 0.015,
        "gift_tax_children": 0.00
    })


def get_tax_rates(canton_code: str) -> dict:
    """
    Get specific tax rates for a canton.

    Args:
        canton_code (str): 2-letter canton code

    Returns:
        dict: Dictionary with tax rates
    """
    canton_data = get_canton_data(canton_code)
    return {
        "real_estate_gains_tax": canton_data["real_estate_gains_tax"],
        "transfer_tax": canton_data["transfer_tax"],
        "gift_tax_children": canton_data["gift_tax_children"],
        "service_fee_rate": DEFAULT_SERVICE_FEE_RATE
    }


def get_canton_name(canton_code: str) -> str:
    """
    Get the full name of a canton.

    Args:
        canton_code (str): 2-letter canton code

    Returns:
        str: Full canton name
    """
    canton_data = get_canton_data(canton_code)
    return canton_data["name"]

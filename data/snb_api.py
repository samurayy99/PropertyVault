# helvetia_wert/data/snb_api.py
"""
State-of-the-Art SNB API client for the Helvetia Wert project.
This module correctly handles annual data responses from the SNB for certain
data series and returns honest results without fake fallbacks.
"""
import requests
import logging
from typing import Optional, Dict
from datetime import datetime

# --- Configuration ---
logging.basicConfig(level=logging.INFO,
                    format='%(asctime)s - %(levelname)s - %(message)s')
SNB_API_BASE_URL = "https://data.snb.ch/api/cube"

# --- Mappings ---
PROPERTY_TYPE_MAP: Dict[str, str] = {
    "Einfamilienhaus": "EH", "Eigentumswohnung": "EW", "Mehrfamilienhaus": "MW"
}
CANTON_TO_REGION_MAP: Dict[str, str] = {
    "ZH": "RZ", "LU": "RI", "UR": "RI", "SZ": "RI", "OW": "RI", "NW": "RI", "ZG": "RI", "BE": "RB0",
    "FR": "GS", "VD": "GS", "VS": "GS", "NE": "GS", "GE": "GS", "JU": "GS", "BS": "RN", "BL": "RN",
    "SO": "RN", "AG": "RN", "GL": "RO", "SH": "RO", "AR": "RO", "AI": "RO", "SG": "RO", "GR": "RO",
    "TG": "RO", "TI": "RS",
}

# --- Core Functions ---


def get_value_development(
    property_type: str, canton_code: str, start_date: str, end_date: Optional[str] = None
) -> Optional[float]:
    """
    Calculates the value development. Handles annual data from the SNB API.
    """
    if not end_date:
        now = datetime.now()
        end_date = f"{now.year}-Q{(now.month - 1) // 3 + 1}"

    api_property_code = PROPERTY_TYPE_MAP.get(property_type)
    api_region_code = CANTON_TO_REGION_MAP.get(canton_code)

    if not api_property_code or not api_region_code:
        logging.warning(f"Invalid property type or canton.")
        return None

    # We now know we need to work with years for this API call.
    start_year = start_date.split('-')[0]
    end_year = end_date.split('-')[0]
    dim_selection = f"D0({api_property_code}),D1({api_region_code}),D2(T)"

    try:
        # Request the full year range
        data = _fetch_snb_data(
            "plimoinreg", dim_selection, start_year, end_year)
        if not data or not data.get('timeseries'):
            return None

        series_list = data.get('timeseries', [])
        if not series_list:
            return None

        values = series_list[0].get('values', [])
        if not values:
            logging.warning("SNB API: 'values' array is empty.")
            return None

        date_to_value_map = {obs['date']: obs['value']
                             for obs in values if 'date' in obs and 'value' in obs}

        if not date_to_value_map:
            logging.warning("Could not parse any date-value pairs.")
            return None

        # Find start and end values using YEAR keys
        start_value = date_to_value_map.get(start_year)

        # For the end value, find the latest available year in our data
        last_available_year = sorted(date_to_value_map.keys())[-1]
        end_value = date_to_value_map.get(
            end_year) or date_to_value_map.get(last_available_year)

        if start_value is None or end_value is None or start_value == 0:
            logging.error(
                f"Missing data for start year '{start_year}' or end year '{end_year}'. Found data for years: {list(date_to_value_map.keys())}")
            return None

        return end_value / start_value

    except Exception as e:
        logging.error(
            f"An unexpected error occurred during SNB data processing: {e}")
        return None


def get_last_update_timestamp(cube: str = "plimoinreg") -> Optional[str]:
    try:
        url = f"{SNB_API_BASE_URL}/{cube}/lastUpdate"
        response = requests.get(url, timeout=5)
        response.raise_for_status()
        return response.text.strip()
    except requests.exceptions.RequestException as e:
        logging.error(
            f"Failed to fetch last update timestamp for '{cube}': {e}")
        return None  # Return None on error, NOT a fake date


def _fetch_snb_data(cube: str, dim_sel: str, from_date: str, to_date: str) -> Optional[dict]:
    url = f"{SNB_API_BASE_URL}/{cube}/data/json/en"
    params = {"dimSel": dim_sel, "fromDate": from_date, "toDate": to_date}
    try:
        logging.info(
            f"Requesting SNB data from '{cube}' with params: {params}")
        response = requests.get(url, params=params, timeout=10)
        response.raise_for_status()
        return response.json()
    except requests.exceptions.RequestException as e:
        logging.error(f"SNB API request failed for cube '{cube}': {e}")
        return None


# --- Explicit exports for external modules ---
__all__ = [
    "get_value_development",
    "get_last_update_timestamp",
    "PROPERTY_TYPE_MAP",
    "CANTON_TO_REGION_MAP"
]

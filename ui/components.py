# helvetia_wert/ui/components.py

import streamlit as st
from datetime import datetime
from data.snb_api import PROPERTY_TYPE_MAP
# Wichtig: Importiere die Kantonsdaten
from data.kanton_data import KANTON_DATA


def get_property_inputs() -> dict:
    """
    Render and return all necessary property inputs from the user.
    """
    st.sidebar.header("Immobilien-Parameter")

    # --- English variables, German UI labels ---
    property_type = st.sidebar.selectbox(
        label="Liegenschaftstyp",
        options=list(PROPERTY_TYPE_MAP.keys())
    )

    original_purchase_price = st.sidebar.number_input(
        label="Ursprünglicher Kaufpreis (CHF)",
        min_value=10_000,
        value=1_000_000,
        step=10_000,
        format="%d"
    )

    purchase_year = st.sidebar.selectbox(
        label="Kaufjahr",
        options=range(datetime.now().year, 1999, -1)
    )

    purchase_quarter = st.sidebar.selectbox(
        label="Kaufquartal",
        options=["Q1", "Q2", "Q3", "Q4"]
    )

    canton_code = st.sidebar.selectbox(
        label="Kanton",
        options=list(KANTON_DATA.keys())  # KORREKT: Dynamisch und vollständig
    )

    outstanding_mortgage = st.sidebar.number_input(
        label="Aktuelle Hypothek (CHF)",
        min_value=0,
        value=500_000,
        step=10_000,
        format="%d"
    )

    return {
        "property_type": property_type,
        "original_purchase_price": original_purchase_price,
        "purchase_date": f"{purchase_year}-{purchase_quarter}",
        "canton_code": canton_code,
        "outstanding_mortgage": outstanding_mortgage
    }


def show_snb_info_panel():
    """
    Show info panel specifically for SNB-powered analysis.
    """
    st.sidebar.markdown("---")
    st.sidebar.success(
        "📊 **SNB Integration aktiv**: Deine Immobilie wird mit echten Schweizer Marktdaten "
        "analysiert. Die Wertentwicklung basiert auf offiziellen SNB-Indizes."
    )


def show_alert_if_data_invalid(property_value, mortgage):
    """
    Shows a warning if inputs don't make sense.
    """
    if property_value <= 0 or mortgage < 0 or mortgage >= property_value:
        st.warning(
            "Bitte geben Sie einen positiven Immobilienwert und eine Hypothek ein, die geringer ist als der Immobilienwert.")

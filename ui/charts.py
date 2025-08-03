# helvetia_wert/ui/charts.py
"""
Charts and visualization module for Helvetia Wert.
Provides professional data visualization for equity release analysis.
"""

import streamlit as st
import plotly.graph_objects as go
import plotly.express as px


def display_final_dashboard(results: dict):
    """
    Renders the final, polished results dashboard.
    """
    # Check if releasable equity is available
    if results.get('releasable_equity', 0) <= 0:
        st.warning("⚠️ **Kein freisetzbares Kapital:** Basierend auf Ihren Angaben und der 80%-Belehnungsgrenze kann aktuell kein zusätzliches Kapital freigesetzt werden.")
        return  # Wichtig: Die Funktion hier beenden

    # Add responsive CSS for KPI cards
    st.markdown("""
        <style>
        /* Responsive KPI Cards */
        .stMetric {
            font-size: 1.2rem !important;
            min-width: 150px;
            margin-bottom: 1.2em;
        }
        @media (max-width: 900px) {
            .stMetric {
                font-size: 1.1rem !important;
            }
            .stColumns {
                flex-direction: column !important;
            }
        }
        /* Prevent text truncation */
        .stMetric > div > div {
            white-space: nowrap !important;
            overflow: visible !important;
        }
        </style>
    """, unsafe_allow_html=True)

    st.header("💡 Ihr Potenzial auf einen Blick")

    # --- 1. Key Performance Indicators (KPIs) - 2x2 Grid instead of 1x4 ---
    # First row
    col1, col2 = st.columns(2)
    with col1:
        st.metric(
            label="Freisetzbares Kapital",
            value=f"CHF {results['releasable_equity']:,.0f}",
            help="Der Brutto-Betrag, den Sie maximal beleihen können (basierend auf 80% LTV)."
        )
    with col2:
        st.metric(
            label="Geschätzte Gesamtkosten",
            value=f"CHF {results['total_fees']:,.0f}",
            delta_color="inverse",
            help="Summe aus unserer Service Fee und den geschätzten kantonalen Steuern."
        )

    # Second row
    col3, col4 = st.columns(2)
    with col3:
        st.metric(
            label="Netto-Auszahlung",
            value=f"CHF {results['net_release']:,.0f}",
            help="Der Betrag, der Ihnen nach Abzug aller Kosten tatsächlich zur Verfügung steht."
        )
    with col4:
        st.metric(
            label="Wertzuwachs seit Kauf",
            value=f"CHF {results['value_gain']:,.0f}",
            delta_color="off",
            help="Geschätzte Wertsteigerung Ihrer Immobilie basierend auf SNB-Daten."
        )

    st.markdown("---")

    # --- 2. Capital Distribution Pie Chart ---
    st.subheader("Aufteilung des freigesetzten Kapitals")
    labels = ['Netto-Auszahlung', 'Servicegebühr', 'Geschätzte Steuern']
    values = [
        results.get('net_release', 0),
        results.get('service_fee', 0),
        results.get('total_taxes', 0)
    ]
    # To avoid creating a pie chart with only one zero value if no equity can be released
    if sum(values) > 0:
        fig = go.Figure(data=[go.Pie(labels=labels, values=values, hole=0.4,
                                     marker_colors=['#00b0f0', '#ff8c00', '#ff4b4b'])])
        fig.update_traces(textinfo='percent+label', textfont_size=14)
        fig.update_layout(height=300, margin=dict(l=20, r=20, t=40, b=20),
                          legend=dict(orientation="h", yanchor="bottom", y=-0.2, xanchor="center", x=0.5))
        st.plotly_chart(fig, use_container_width=True)

    # --- 3. Disclaimer and Timestamp ---
    snb_timestamp = results.get("snb_last_update", "N/A")
    st.caption(
        f"""
        Datenbasis: SNB-Immobilienpreisindex, Stand: {snb_timestamp}. 
        Alle Werte sind unverbindliche Schätzungen für ein typisches Szenario. 
        Für eine verbindliche, auf Ihre persönliche Situation zugeschnittene Analyse, 
        vereinbaren Sie bitte einen Termin mit unseren Experten von Old School GmbH.
        """
    )


def display_equity_charts(results: dict):
    """
    Legacy function for backward compatibility.
    Now redirects to the new dashboard.
    """
    display_final_dashboard(results)


def display_property_metrics(results: dict):
    """
    Display property-specific metrics in a clean format.
    """
    st.subheader("🏠 Immobilien-Details")

    col1, col2 = st.columns(2)
    with col1:
        st.metric(
            "Aktueller Immobilienwert",
            f"CHF {results['property_value']:,.0f}"
        )
        st.metric(
            "Aktuelle Hypothek",
            f"CHF {results['mortgage']:,.0f}"
        )

    with col2:
        st.metric(
            "Eigenkapital-Quote",
            f"{results['equity_ratio']:.1%}"
        )
        st.metric(
            "Max. Beleihungswert (80% LTV)",
            f"CHF {results['max_loan']:,.0f}"
        )


def display_fee_breakdown(results: dict):
    """
    Display detailed fee breakdown.
    """
    st.subheader("💰 Detaillierte Kostenaufstellung")

    col1, col2, col3 = st.columns(3)
    with col1:
        st.metric(
            "Servicegebühr (1.5%)",
            f"CHF {results.get('service_fee', 0):,.0f}"
        )
    with col2:
        st.metric(
            "Grundstückgewinnsteuer",
            f"CHF {results.get('real_estate_gains_tax', 0):,.0f}"
        )
    with col3:
        st.metric(
            "Handänderungssteuer",
            f"CHF {results.get('transfer_tax', 0):,.0f}"
        )

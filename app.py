# helvetia_wert/app.py

import streamlit as st
from ui.components import get_property_inputs, show_snb_info_panel
from core.equity_release import calculate_equity_release_with_snb
from core.fee_model import calculate_fees_and_taxes, calculate_scenario_comparison
from ui.charts import display_final_dashboard
from data.snb_api import get_value_development, get_last_update_timestamp

# --- Load custom CSS for professional styling ---


def load_css(file_name):
    with open(file_name) as f:
        st.markdown(f'<style>{f.read()}</style>', unsafe_allow_html=True)


load_css("assets/styles.css")

# --- 1. Page Configuration & Title ---
st.set_page_config(
    page_title="PropertyVault – Swiss Equity Release Simulator",
    page_icon="🏦",
    layout="wide"
)

st.title("🏦 PropertyVault")
st.subheader("The Swiss Equity Release Simulator for Property Owners and Banks")
st.markdown("---")

# --- 2. Input Form in der Sidebar ---
with st.sidebar:
    # Get property inputs without form wrapper
    property_data = get_property_inputs()

    # Clean submit button without form wrapper
    submit_button = st.button("Potenzial berechnen", use_container_width=True)

    # Show SNB info panel below the button
    show_snb_info_panel()

# --- 3. Berechnungs- und Anzeigelogik (Wird NUR bei Klick ausgeführt) ---
if submit_button:
    # Get value development from SNB
    value_multiplier = get_value_development(
        property_type=property_data["property_type"],
        canton_code=property_data["canton_code"],
        start_date=property_data["purchase_date"]
    )

    if value_multiplier:
        # Calculate current estimated value
        estimated_current_value = property_data["original_purchase_price"] * \
            value_multiplier

        # --- ANZEIGE IN SAUBEREN CONTAINERN ---

        with st.container(border=True):
            st.header("📊 Immobilien-Wertentwicklung (SNB-Daten)")

            # Display SNB results - Responsive 2x2 layout
            # First row
            col1, col2 = st.columns(2)
            with col1:
                st.metric(
                    "Ursprünglicher Kaufpreis",
                    f"CHF {property_data['original_purchase_price']:,}",
                    delta=None
                )
            with col2:
                st.metric(
                    "Wertentwicklung",
                    f"{((value_multiplier - 1) * 100):.1f}%",
                    delta=f"{((value_multiplier - 1) * 100):.1f}%"
                )

            # Second row
            col3, col4 = st.columns(2)
            with col3:
                st.metric(
                    "Aktueller Schätzwert",
                    f"CHF {estimated_current_value:,.0f}",
                    delta=f"CHF {estimated_current_value - property_data['original_purchase_price']:,.0f}"
                )
            with col4:
                st.metric(
                    "Wertzuwachs (CHF)",
                    f"CHF {estimated_current_value - property_data['original_purchase_price']:,.0f}",
                    delta=f"{((value_multiplier - 1) * 100):.1f}%"
                )

        # --- 4. Core Logic Calculation & Display ---
        if estimated_current_value > 0 and property_data["outstanding_mortgage"] >= 0 and property_data["outstanding_mortgage"] < estimated_current_value:
            # Calculate equity release using SNB-integrated logic
            equity_results = calculate_equity_release_with_snb(
                original_purchase_price=property_data["original_purchase_price"],
                value_multiplier=value_multiplier,
                mortgage=property_data["outstanding_mortgage"],
                canton_code=property_data["canton_code"]
            )

            # Calculate fees and taxes using the fee model
            value_gain = equity_results["value_gain"]
            fee_results = calculate_fees_and_taxes(
                releasable_equity=equity_results["releasable_equity"],
                property_value=equity_results["property_value"],
                value_gain=value_gain,
                canton_code=property_data["canton_code"],
                scenario="cash_out"
            )

            # Combine equity and fee results
            combined_results = {**equity_results, **fee_results}

            # Add SNB timestamp
            snb_timestamp = get_last_update_timestamp()
            combined_results['snb_last_update'] = snb_timestamp

            # Display the final dashboard in container
            with st.container(border=True):
                display_final_dashboard(combined_results)

            # --- 5. Scenario Analysis ---
            with st.container(border=True):
                st.header("Szenarien-Analyse")
                st.markdown(
                    "Vergleichen Sie, wie sich verschiedene Verwendungszwecke auf Ihre Finanzen auswirken.")

                # Pre-calculate all scenarios
                scenarios = calculate_scenario_comparison(
                    releasable_equity=equity_results["releasable_equity"],
                    property_value=equity_results["property_value"],
                    value_gain=equity_results["value_gain"],
                    canton_code=property_data["canton_code"]
                )

                # Create interactive tabs using REAL data from our calculations
                tab1, tab2, tab3 = st.tabs(
                    ["Kapital beziehen (Cash Out)", "Schenkung an Nachkommen", "Renovierung"])

                with tab1:
                    cash_out_data = scenarios['cash_out']
                    st.metric("Netto-Auszahlung in diesem Szenario",
                              f"CHF {cash_out_data['net_release']:,.0f}")
                    st.info(
                        "Ideal zur Diversifikation Ihres Vermögens oder für neue Investitionen.")

                with tab2:
                    gift_data = scenarios['gift']
                    st.metric("Verfügbarer Betrag für Schenkung (Netto)",
                              f"CHF {gift_data['net_release']:,.0f}")
                    if gift_data['total_taxes'] == 0:
                        st.success(
                            "Glückwunsch! In Ihrem Kanton sind Schenkungen an direkte Nachkommen voraussichtlich steuerfrei.")
                    else:
                        st.warning(
                            f"Achtung: In Ihrem Kanton fällt eine geschätzte Schenkungssteuer von CHF {gift_data['gift_tax']:,.0f} an.")

                with tab3:
                    st.metric("Verfügbares Budget für Renovierung",
                              f"CHF {equity_results['releasable_equity']:,.0f}")
                    st.info("Wertsteigernde Renovationen können bei einem späteren Verkauf potenziell von der Grundstückgewinnsteuer abgezogen werden. In diesem Szenario fallen vorerst keine Gewinnsteuern an.")

        else:
            # Show validation alert
            st.error(
                "❌ Ungültige Eingaben: Bitte überprüfen Sie Ihre Immobiliendaten.")
            st.info("Der Immobilienwert muss größer als die Hypothek sein.")

    else:
        st.error(
            "❌ Konnte keine SNB-Daten für diese Kombination abrufen. Bitte überprüfe deine Eingaben.")
        st.info(
            "💡 Tipp: Versuche andere Kantone oder Liegenschaftstypen, falls Daten nicht verfügbar sind.")
else:
    # Das wird nur angezeigt, bevor der Button geklickt wurde
    st.info("Bitte geben Sie Ihre Immobiliendaten in der Seitenleiste ein und klicken Sie auf 'Potenzial berechnen'.")

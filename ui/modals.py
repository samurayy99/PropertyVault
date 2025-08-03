# helvetia_wert/ui/modals.py

import streamlit as st


def info_modal(title: str, content: str, button_text="More info"):
    """
    Show a modal-like expandable info box.
    """
    with st.expander(f"ℹ️ {title}", expanded=False):
        st.markdown(content, unsafe_allow_html=True)


def fee_breakdown_modal(fees: dict):
    """
    Show a detailed breakdown of fees and taxes in a modal/expander.
    """
    with st.expander("💸 View full fee & tax breakdown", expanded=False):
        st.subheader("Transaction Fees & Taxes")
        st.markdown(f"""
        - **Transaction Fee:** {fees.get('transaction_fee', 0):,.0f} CHF  
        - **Estimated Tax:** {fees.get('estimated_tax', 0):,.0f} CHF  
        - **Tax Rate:** {fees.get('tax_rate', 0)*100:.1f}%
        """)
        if fees.get("schenking_note"):
            st.info(fees["schenking_note"])
        st.markdown("---")
        net_proceeds = fees.get("releasable_equity", 0) - \
            fees.get("transaction_fee", 0) - fees.get("estimated_tax", 0)
        st.metric("Net Proceeds (after all costs)", f"{net_proceeds:,.0f} CHF")


def canton_info_modal(canton_code: str, canton_data: dict):
    """
    Show detailed canton information in a modal/expander.
    """
    c = canton_data.get(canton_code, canton_data.get("ZH"))
    with st.expander(f"🏷️ Canton Details – {c['name']}", expanded=False):
        st.markdown(f"""
        - **Standard Tax Rate:** {c['tax_rate']*100:.1f}%  
        - **Transaction Fee:** {c['transaction_fee']*100:.2f}%  
        - *(Values are demo estimates; check with your local authority for binding info.)*
        """)


def scenario_modal():
    """
    Show a modal listing possible scenarios and their impact.
    """
    with st.expander("🧩 What can I do with released equity?", expanded=False):
        st.markdown("""
        - **Renovation**: Increase property value, may be partially tax deductible.
        - **Mortgage Amortization**: Reduce long-term interest, improve net worth.
        - **Gift/Transfer to Family**: Possible tax implications, especially for larger gifts.
        - **New Investment**: Use capital for other opportunities – diversify your portfolio!
        """)

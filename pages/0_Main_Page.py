import streamlit as st

st.markdown('<div class="seal" aria-hidden="true">期</div>', unsafe_allow_html=True)
st.title("Institutional futures, as a position book")
st.markdown("Two series. Futures positioning by institution, and the USD/TWD open.")

st.page_link(
    "pages/1_Futures.py",
    label="Futures institutional book",
    help="Net trading and open interest for TAIFEX futures, by institution",
)

st.page_link(
    "pages/2_USDTWD.py",
    label="USD/TWD open",
    help="Daily open of USD/TWD",
)

st.caption("Source: Taiwan Futures Exchange. USD/TWD is the daily open print.")

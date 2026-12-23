import streamlit as st
from utils.theme import apply_theme

st.set_page_config(
    page_title="TAIFEX desk",
    layout="wide",
    initial_sidebar_state="expanded",
)

apply_theme()

main_page = st.Page("pages/0_Main_Page.py", title="Home", default=True)
futures_page = st.Page("pages/1_Futures.py", title="Futures")
usdtwd_page = st.Page("pages/2_USDTWD.py", title="USD/TWD")

pg = st.navigation([main_page, futures_page, usdtwd_page])
pg.run()

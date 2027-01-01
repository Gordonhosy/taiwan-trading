import streamlit as st
from utils.theme import apply_theme

st.set_page_config(
    page_title="TAIFEX desk",
    layout="wide",
    initial_sidebar_state="collapsed",
)

apply_theme()

main_page = st.Page("pages/0_Main_Page.py", title="Overview", default=True)
futures_page = st.Page("pages/1_Futures.py", title="Futures", url_path="futures")
usdtwd_page = st.Page("pages/2_USDTWD.py", title="USD/TWD", url_path="usdtwd")

pg = st.navigation([main_page, futures_page, usdtwd_page], position="hidden")
pg.run()

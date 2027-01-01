import streamlit as st

from utils.chrome import render_bar, render_overview, shell_script
from utils.desk import build_overview
from utils.theme import active_palette

render_bar("OVERVIEW")
st.html(render_overview(build_overview(), active_palette()) + shell_script(), unsafe_allow_javascript=True)

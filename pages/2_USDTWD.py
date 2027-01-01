from datetime import date

import pandas as pd
import plotly.express as px
import streamlit as st

from utils.chrome import footer, page_header, render_bar, shell_script
from utils.dates import PRESETS, default_range
from utils.desk import load_fx
from utils.s3 import DataError, read_s3_text
from utils.theme import active_palette, palette_tokens, style_figure

palette = active_palette()
_, tokens = palette_tokens(palette)
render_bar("USD/TWD")

if "usdtwd_date_range" not in st.session_state:
    st.session_state.usdtwd_date_range = default_range()

try:
    df = load_fx()
except DataError as e:
    st.html(f'<section class="panel"><p class="brief">{e}</p></section>')
    st.html(footer("USD/TWD", "UNREAD", "1 SERIES"))
    st.stop()

df = df.copy()
df["date"] = pd.to_datetime(df["date"]).dt.date
latest = df["date"].max()
last_refreshed = read_s3_text("usdtwd/last_update.txt")
ordered = df.sort_values("date")
last_open = float(ordered["open"].iloc[-1]) if not ordered.empty else None
prior = float(ordered["open"].iloc[-2]) if len(ordered) > 1 else None
delta = None if last_open is None or prior is None else last_open - prior
delta_txt = "no prior" if delta is None else f"{delta:+.3f} vs prior"
value = f"{last_open:.3f}" if last_open is not None else "—"
header = page_header(
    "DAILY OPEN",
    "USD/TWD",
    f"Data through {latest}. Refreshed {last_refreshed} HKT. {delta_txt}.",
    value,
    "OPEN",
    "LIVE" if last_open is not None else "EMPTY",
    "",
)
st.html(header)
left, chart_col, side = st.columns([1, 2.3, 1], gap="small")
with left:
    with st.container(key="controls"):
        st.html('<div class="section-title"><h2>Window</h2></div>')
        cols = st.columns(5, gap="small")
        for i, (label, days) in enumerate(PRESETS.items()):
            span = 0
            if isinstance(st.session_state.usdtwd_date_range, tuple) and len(st.session_state.usdtwd_date_range) == 2:
                span = (st.session_state.usdtwd_date_range[1] - st.session_state.usdtwd_date_range[0]).days
            kind = "primary" if abs(span - days) <= 1 else "secondary"
            if cols[i].button(label, key=f"usdtwd_{label}", type=kind):
                end = date.today()
                start = end - pd.Timedelta(days=days)
                st.session_state.usdtwd_date_range = (start, end)
                st.rerun()
        date_range = st.date_input("Date range", value=st.session_state.usdtwd_date_range)
        if isinstance(date_range, tuple) and len(date_range) == 2:
            st.session_state.usdtwd_date_range = date_range

start_d, end_d = st.session_state.usdtwd_date_range
filtered = df.loc[(df["date"] >= start_d) & (df["date"] <= end_d)]

with chart_col:
    with st.container(key="chart"):
        st.html('<div class="section-title"><h2>Daily open</h2></div>')
        if filtered.empty:
            st.html('<p class="note">No prints in this window. Widen the range.</p>')
        else:
            fig = px.line(filtered, x="date", y="open", labels={"open": "Open", "date": "Date"})
            fig.update_traces(line_color=tokens["signal"], line_width=1.5, marker_size=0)
            if len(filtered):
                last = filtered.iloc[-1]
                fig.add_scatter(
                    x=[last["date"]],
                    y=[last["open"]],
                    mode="markers",
                    marker=dict(color=tokens["hot"], size=7),
                    name="Last",
                    showlegend=False,
                )
            style_figure(fig, palette)
            st.plotly_chart(fig, width="stretch", config={"displayModeBar": False})
            st.html('<p class="note">&gt; Daily open of USD/TWD. One series, one hue.</p>')

with side:
    window = filtered["open"] if not filtered.empty else ordered["open"]
    hi = f"{float(window.max()):.3f}" if len(window) else "—"
    lo = f"{float(window.min()):.3f}" if len(window) else "—"
    with st.container(key="side"):
        st.html(
            f"""
<div class="section-title"><h2>Print</h2></div>
<div class="fx-amt">{value}</div>
<div class="delta {'warn' if delta and abs(delta) >= 0.05 else 'mute'}">{delta_txt}</div>
<div class="trio">
  <div><span>HIGH</span><b class="mono">{hi}</b></div>
  <div><span>LOW</span><b class="mono">{lo}</b></div>
  <div><span>ROWS</span><b class="mono">{len(filtered)}</b></div>
</div>
"""
        )

st.html(footer("USD/TWD", f"THROUGH {latest}", "1 SERIES") + shell_script(), unsafe_allow_javascript=True)

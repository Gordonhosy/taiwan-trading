import pandas as pd
import plotly.express as px
import streamlit as st

from utils.chrome import footer, page_header, render_bar, shell_script
from utils.desk import OI_COL, load_futures
from utils.s3 import DataError, read_s3_text
from utils.theme import active_palette, palette_tokens, style_figure

palette = active_palette()
_, tokens = palette_tokens(palette)
render_bar("FUTURES")
header_slot = st.empty()

try:
    df = load_futures()
except DataError as e:
    st.html(f'<section class="panel"><p class="brief">{e}</p></section>')
    st.html(footer("FUTURES", "UNREAD", "1 SERIES"))
    st.stop()

if df.empty:
    st.html('<section class="panel"><p class="brief">No futures rows in the book.</p></section>')
    st.html(footer("FUTURES", "EMPTY", "1 SERIES"))
    st.stop()

has_trading_value = "trading_value_ntd" in df.columns
has_open_interest_value = "open_interest_value_ntd" in df.columns
institution_map = {
    "自營商": "Dealers",
    "投信": "Investment Trusts",
    "外資及陸資": "Foreign Investors",
}
df = df[df["身份別"] != "期貨合計"].copy()
df["Institution"] = df["身份別"].map(institution_map).fillna(df["身份別"])
df["日期"] = pd.to_datetime(df["日期"], errors="coerce")
valid_dates = df["日期"].dropna()
if valid_dates.empty:
    st.html('<section class="panel"><p class="brief">No valid dates in the book.</p></section>')
    st.stop()

date_min = valid_dates.min().date()
date_max = valid_dates.max().date()
if "date_range" not in st.session_state:
    default_start = max(date_min, date_max - pd.Timedelta(days=30))
    st.session_state.date_range = (default_start, date_max)

official_order = [
    "臺股期貨",
    "電子期貨",
    "金融期貨",
    "小型臺指期貨",
    "微型臺指期貨",
    "小型電子期貨",
    "小型金融期貨",
    "股票期貨",
    "ETF期貨",
    "櫃買指數期貨",
    "非金電期貨",
    "富櫃200期貨",
    "臺灣中型100期貨",
    "臺灣永續期貨",
    "臺灣生技期貨",
    "半導體30期貨",
    "航運期貨",
    "東證期貨",
    "美國標普500期貨",
    "美國那斯達克100期貨",
    "美國道瓊期貨",
    "美國費城半導體期貨",
    "英國富時100期貨",
    "期貨 小計",
    "期貨合計",
]
ticker_map = {
    "臺股期貨": "TX",
    "電子期貨": "TE",
    "金融期貨": "TF",
    "小型臺指期貨": "MTX",
    "微型臺指期貨": "MXF",
    "小型電子期貨": "MTE",
    "小型金融期貨": "MTF",
}

left, chart_col, side = st.columns([1.05, 2.4, 1], gap="small")
with left:
    with st.container(key="controls"):
        st.html('<div class="section-title"><h2>Window</h2></div>')
        cols = st.columns(5, gap="small")
        presets = {"1W": 7, "1M": 30, "3M": 90, "6M": 180, "1Y": 365}
        start_now, end_now = st.session_state.date_range
        span = (end_now - start_now).days
        for i, (label, days) in enumerate(presets.items()):
            kind = "primary" if abs(span - days) <= 1 and end_now == date_max else "secondary"
            if cols[i].button(label, key=f"preset_{label}", type=kind):
                new_start = max(date_min, date_max - pd.Timedelta(days=days))
                st.session_state.date_range = (new_start, date_max)
                st.rerun()
        date_range = st.date_input(
            "Date range",
            value=st.session_state.date_range,
            min_value=date_min,
            max_value=date_max,
        )
        if isinstance(date_range, tuple) and len(date_range) == 2:
            st.session_state.date_range = date_range
            start_d, end_d = date_range
        else:
            start_d, end_d = st.session_state.date_range

        date_mask = (df["日期"].dt.date >= start_d) & (df["日期"].dt.date <= end_d)
        existing_contracts = set(df.loc[date_mask, "商品名稱"].unique())
        available_contracts = []
        contract_display_map = {}
        for c in official_order:
            if c in existing_contracts:
                ticker = ticker_map.get(c, "")
                display_name = f"{c} ({ticker})" if ticker else c
                available_contracts.append(display_name)
                contract_display_map[display_name] = c
        extra = [c for c in sorted(existing_contracts) if c not in official_order]
        available_contracts.extend(extra)
        for e in extra:
            contract_display_map[e] = e
        if "selected_contract" not in st.session_state or st.session_state.selected_contract not in available_contracts:
            preferred = next((n for n, raw in contract_display_map.items() if raw == "臺股期貨"), None)
            st.session_state.selected_contract = preferred or (available_contracts[0] if available_contracts else None)
        selected_contract = st.selectbox(
            "Contract",
            available_contracts,
            index=available_contracts.index(st.session_state.selected_contract) if st.session_state.selected_contract in available_contracts else 0,
            key="contract_selectbox",
        )
        st.session_state.selected_contract = selected_contract
        selected_contracts = [contract_display_map.get(selected_contract, selected_contract)] if selected_contract else []
        all_institutions = sorted(df["Institution"].unique())
        selected_institutions = st.multiselect("Institutions", all_institutions, default=all_institutions)
        measure = st.selectbox("Measure", ["Number of contracts", "Trading value NTD", "Trading value USD"])
        category = st.selectbox("Value", ["Open Interest", "Trading volume"])

if measure == "Number of contracts":
    if category == "Open Interest":
        y_col = OI_COL
        y_label = "Contracts"
        chart_title = "NET OPEN INTEREST"
    else:
        y_col = "多空交易口數淨額"
        y_label = "Contracts"
        chart_title = "NET TRADING VOLUME"
elif measure == "Trading value NTD":
    if category == "Open Interest":
        y_col = "open_interest_value_ntd"
        y_label = "NTD"
        chart_title = "NET OPEN INTEREST"
    else:
        y_col = "trading_value_ntd" if has_trading_value else "多空交易契約金額淨額_千元"
        y_label = "NTD"
        chart_title = "NET TRADING VALUE"
else:
    if category == "Open Interest":
        y_col = "open_interest_value_usd" if has_open_interest_value else "多空未平倉契約金額淨額_千元"
        y_label = "USD"
        chart_title = "NET OPEN INTEREST"
    else:
        y_col = "trading_value_usd" if has_trading_value else "多空交易契約金額淨額_千元"
        y_label = "USD"
        chart_title = "NET TRADING VALUE"

mask = (
    (df["日期"].dt.date >= start_d)
    & (df["日期"].dt.date <= end_d)
    & df["商品名稱"].isin(selected_contracts)
    & df["Institution"].isin(selected_institutions)
)
filtered = df.loc[mask].copy().sort_values(["日期", "Institution", "商品名稱"])
latest = df["日期"].max().strftime("%Y-%m-%d")
last_refreshed = read_s3_text("taifex/last_update.txt")
ticker = ticker_map.get(selected_contracts[0], selected_contracts[0]) if selected_contracts else "—"

trace_style = {
    "Foreign Investors": (tokens["signal"], "solid"),
    "Dealers": (tokens["deep"], "dash"),
    "Investment Trusts": (tokens["signal"], "dot"),
}
core_source = filtered[filtered["Institution"] == "Foreign Investors"]
if core_source.empty:
    core_source = filtered
core_value = "—"
if not core_source.empty and y_col in core_source.columns:
    last_val = pd.to_numeric(core_source.sort_values("日期")[y_col], errors="coerce").dropna()
    if not last_val.empty:
        core_value = f"{last_val.iloc[-1]:,.0f}"

header = page_header(
    ticker,
    "Institutional futures",
    f"Data through {latest}. Refreshed {last_refreshed} HKT.",
    core_value,
    y_label,
    "FOREIGN" if not filtered.empty else "EMPTY",
    "",
)

header_slot.html(header)
with chart_col:
    with st.container(key="chart"):
        st.html(f'<div class="section-title"><h2>{chart_title}</h2></div>')
        if filtered.empty:
            st.html('<p class="note">No rows match this window. Widen the dates or put an institution back.</p>')
        elif y_col not in filtered.columns:
            st.html(f'<p class="note">Column {y_col} is not in the book. Re-process the historical files.</p>')
        else:
            fig = px.line(
                filtered,
                x="日期",
                y=y_col,
                color="Institution",
                labels={"日期": "Date", y_col: y_label, "Institution": "Institution"},
            )
            fig.update_traces(connectgaps=True)
            for tr in fig.data:
                color, dash = trace_style.get(tr.name, (tokens["signal"], "solid"))
                tr.line.color = color
                tr.line.dash = dash
                tr.line.width = 1.5
                tr.mode = "lines"
            style_figure(fig, palette)
            st.plotly_chart(fig, width="stretch", config={"displayModeBar": False})
            st.html("<p class=\"note\">&gt; Taiwan Futures Exchange, institutional futures. Hue is state, dash is institution.</p>")

with side:
    rows = []
    if not filtered.empty and y_col in filtered.columns:
        last_day = filtered["日期"].max()
        snap = filtered[filtered["日期"] == last_day]
        for _, row in snap.iterrows():
            val = pd.to_numeric(row.get(y_col), errors="coerce")
            shown = "—" if pd.isna(val) else f"{val:,.0f}"
            rows.append(
                f'<div class="roster"><b>{row["Institution"].split()[0]}</b><span class="role">{y_label}</span><span class="state ok">{shown}</span><span class="age"></span></div>'
            )
    body = "".join(rows) or '<p class="note">No print on the last day of this window.</p>'
    with st.container(key="side"):
        st.html(f'<div class="section-title"><h2>Last print</h2></div>{body}')

st.html(footer("FUTURES", f"THROUGH {latest}", ticker) + shell_script(), unsafe_allow_javascript=True)

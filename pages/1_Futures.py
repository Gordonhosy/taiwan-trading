import streamlit as st
import pandas as pd
import plotly.express as px
from utils.s3 import load_parquet_from_s3, read_s3_text
from utils.theme import INSTITUTION_COLORS, style_figure

# Page config is handled in app.py (main landing page)

st.page_link("pages/0_Main_Page.py", label="Home")

def _num(series):
    return pd.to_numeric(series, errors="coerce")

def _fill_from_source(df, dest, source, scale=1000):
    if source not in df.columns:
        return
    derived = _num(df[source]) * scale
    if dest not in df.columns:
        df[dest] = derived
    else:
        df[dest] = _num(df[dest]).fillna(derived)

def _fill_derived_values(df):
    _fill_from_source(df, "trading_value_ntd", "多空交易契約金額淨額_千元")
    _fill_from_source(df, "open_interest_value_ntd", "多空未平倉契約金額淨額_千元")
    if not {"open_interest_value_ntd", "trading_value_ntd", "trading_value_usd"} <= set(df.columns):
        return df
    tv_ntd = _num(df["trading_value_ntd"])
    tv_usd = _num(df["trading_value_usd"])
    oi_ntd = _num(df["open_interest_value_ntd"])
    ok = tv_ntd.notna() & tv_usd.notna() & (tv_ntd != 0) & (tv_usd != 0) & oi_ntd.notna()
    derived_usd = (oi_ntd * tv_usd / tv_ntd).round(2)
    derived_usd = derived_usd.where(ok)
    if "open_interest_value_usd" not in df.columns:
        df["open_interest_value_usd"] = derived_usd
    else:
        df["open_interest_value_usd"] = _num(df["open_interest_value_usd"]).fillna(derived_usd)
    return df

@st.cache_data(ttl=300)
def load_data():
    return _fill_derived_values(
        load_parquet_from_s3("taifex/institutional_futures/**/*.parquet", union_by_name=True)
    )

df = load_data()
if df.empty:
    st.error("No data available.")
    st.stop()

# Determine available measures based on columns present
has_trading_value = "trading_value_ntd" in df.columns
has_open_interest_value = "open_interest_value_ntd" in df.columns

# English mappings
institution_map = {
    "自營商": "Dealers",
    "投信": "Investment Trusts",
    "外資及陸資": "Foreign Investors"
}

# Remove "Futures Total" (期貨合計)
df = df[df["身份別"] != "期貨合計"]

df["Institution"] = df["身份別"].map(institution_map).fillna(df["身份別"])

# Sidebar filters
st.sidebar.header("Dates")

# Date range
df["日期"] = pd.to_datetime(df["日期"], errors="coerce")
valid_dates = df["日期"].dropna()
if valid_dates.empty:
    st.error("No valid dates in data.")
    st.stop()
date_min = valid_dates.min().date()
date_max = valid_dates.max().date()

if "date_range" not in st.session_state:
    default_start = max(date_min, date_max - pd.Timedelta(days=30))
    st.session_state.date_range = (default_start, date_max)

cols = st.sidebar.columns(5, gap="small")
presets = {"1W": 7, "1M": 30, "3M": 90, "6M": 180, "1Y": 365}
for i, (label, days) in enumerate(presets.items()):
    if cols[i].button(label, key=f"preset_{label}"):
        new_start = max(date_min, date_max - pd.Timedelta(days=days))
        st.session_state.date_range = (new_start, date_max)
        st.rerun()

date_range = st.sidebar.date_input(
    "Date Range",
    value=st.session_state.date_range,
    min_value=date_min,
    max_value=date_max
)
if isinstance(date_range, tuple) and len(date_range) == 2:
    st.session_state.date_range = date_range
    start_d, end_d = date_range
else:
    # During partial selection or single date, use last valid range
    start_d, end_d = st.session_state.date_range

# Date-filtered contracts for selector
date_mask = (df["日期"].dt.date >= start_d) & (df["日期"].dt.date <= end_d)
existing_contracts = set(df.loc[date_mask, "商品名稱"].unique())

# Official order as they appear on the TAIFEX website table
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

# Preserve website order, only include contracts that exist in current data
available_contracts = []
contract_display_map = {}
for c in official_order:
    if c in existing_contracts:
        ticker = ticker_map.get(c, "")
        display_name = f"{c} ({ticker})" if ticker else c
        available_contracts.append(display_name)
        contract_display_map[display_name] = c

# If any contracts exist that are not in the official list, append them at the end
extra = [c for c in sorted(existing_contracts) if c not in official_order]
available_contracts.extend(extra)
for e in extra:
    contract_display_map[e] = e

# Single contract selector (one at a time)
if "selected_contract" not in st.session_state:
    st.session_state.selected_contract = "臺股期貨" if "臺股期貨" in available_contracts else (available_contracts[0] if available_contracts else None)

if st.session_state.selected_contract not in available_contracts and available_contracts:
    st.session_state.selected_contract = available_contracts[0]

selected_contract = st.sidebar.selectbox(
    "Contract",
    available_contracts,
    index=available_contracts.index(st.session_state.selected_contract) if st.session_state.selected_contract in available_contracts else 0,
    key="contract_selectbox"
)

st.session_state.selected_contract = selected_contract

# For compatibility with existing filters (list of one)
selected_contracts = [selected_contract] if selected_contract else []
selected_contracts = [contract_display_map.get(c, c) for c in selected_contracts]

# Institutions
all_institutions = sorted(df["Institution"].unique())
selected_institutions = st.sidebar.multiselect(
    "Institution Types",
    all_institutions,
    default=all_institutions
)

# Chart metric selectors (for the single plot)
measure = st.sidebar.selectbox(
    "Measure",
    ["Number of contracts", "Trading value NTD", "Trading value USD"]
)

category = st.sidebar.selectbox(
    "Value",
    ["Open Interest", "Trading volume"]
)

if measure == "Number of contracts":
    if category == "Open Interest":
        y_col = "多空未平倉口數淨額"
        y_label = "Number of contracts"
        chart_title = "Net Open Interest (number of contracts) Over Time"
    else:
        y_col = "多空交易口數淨額"
        y_label = "Number of contracts"
        chart_title = "Net Trading Volume (number of contracts) Over Time"
elif measure == "Trading value NTD":
    if category == "Open Interest":
        y_col = "open_interest_value_ntd"
        y_label = "Trading value NTD"
        chart_title = "Net Open Interest Value (NTD) Over Time"
    else:
        y_col = "trading_value_ntd" if has_trading_value else "多空交易契約金額淨額_千元"
        y_label = "Trading value NTD"
        chart_title = "Net Trading Value (NTD) Over Time"
else:  # Trading value USD
    if category == "Open Interest":
        y_col = "open_interest_value_usd" if has_open_interest_value else "多空未平倉契約金額淨額_千元"
        y_label = "Trading value USD"
        chart_title = "Net Open Interest Value (USD) Over Time"
    else:
        y_col = "trading_value_usd" if has_trading_value else "多空交易契約金額淨額_千元"
        y_label = "Trading value USD"
        chart_title = "Net Trading Value (USD) Over Time"

# Apply filters
mask = (
    (df["日期"].dt.date >= start_d) &
    (df["日期"].dt.date <= end_d) &
    df["商品名稱"].isin(selected_contracts) &
    df["Institution"].isin(selected_institutions)
)
filtered = df.loc[mask].copy()
filtered = filtered.sort_values(["日期", "Institution", "商品名稱"])

if filtered.empty:
    st.warning("No data matches the current filters.")
    st.stop()

# Main title
st.title("Institutional futures")

# Show data freshness
latest = df["日期"].max().strftime("%Y-%m-%d")
last_refreshed = read_s3_text("taifex/last_update.txt")
st.caption(f"Data through {latest}. Refreshed {last_refreshed} HKT.")

# Single unified chart
if y_col not in filtered.columns:
    st.error(f"Column '{y_col}' not found in data. Please re-process all historical files.")
    st.stop()

fig = px.line(
    filtered,
    x="日期",
    y=y_col,
    color="Institution",
    color_discrete_map=INSTITUTION_COLORS,
    markers=True,
    title=chart_title,
    labels={
        "日期": "Date",
        y_col: y_label,
        "Institution": "Institution",
        "商品名稱": "Contract"
    }
)
fig.update_traces(connectgaps=True)
style_figure(fig)
st.plotly_chart(fig, use_container_width=True)

st.caption("Data source: https://www.taifex.com.tw/cht/3/futContractsDate")

import streamlit as st

SHEET = "#E8EEF2"
SLIP = "#F7FAFB"
INK = "#162028"
SLATE = "#3F4E59"
RULE = "#C5D0D8"
HARBOR = "#1B4F8A"
BRASS = "#8A5A12"
INKBLUE = "#3D4F6F"
SEAL = "#B42318"

INSTITUTION_COLORS = {
    "Dealers": HARBOR,
    "Investment Trusts": BRASS,
    "Foreign Investors": INKBLUE,
}

_CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Noto+Sans+TC:wght@400;500;600&family=Noto+Serif+TC:wght@500;600&display=swap');

:root {
  --sheet: #E8EEF2;
  --slip: #F7FAFB;
  --ink: #162028;
  --slate: #3F4E59;
  --rule: #C5D0D8;
  --harbor: #1B4F8A;
  --seal: #B42318;
}

html, body, [class*="css"] {
  font-family: "Noto Sans TC", "PingFang TC", "Microsoft JhengHei", sans-serif;
  color: var(--ink);
}

.stApp {
  background: var(--sheet);
  color: var(--ink);
}

[data-testid="stHeader"] {
  background: transparent;
}

[data-testid="stDecoration"] {
  display: none;
}

[data-testid="stSidebar"] {
  background: var(--slip);
  border-right: 1px solid var(--rule);
}

[data-testid="stSidebar"] > div:first-child {
  background: var(--slip);
}

h1, h2, h3, [data-testid="stHeading"] h1 {
  font-family: "Noto Serif TC", "PMingLiU", serif !important;
  font-weight: 500 !important;
  letter-spacing: -0.015em;
  color: var(--ink) !important;
}

h1 {
  font-size: 2.35rem !important;
  line-height: 1.2 !important;
}

[data-testid="stCaptionContainer"],
[data-testid="stCaptionContainer"] p {
  color: var(--slate) !important;
  font-size: 0.92rem !important;
}

.stButton > button,
.stDownloadButton > button,
[data-testid="stBaseButton-secondary"],
[data-testid="stBaseButton-primary"] {
  border-radius: 2px !important;
  border: 1px solid var(--rule) !important;
  background: var(--slip) !important;
  color: var(--ink) !important;
  font-family: "Noto Sans TC", "Microsoft JhengHei", sans-serif !important;
  font-weight: 500 !important;
  box-shadow: none !important;
}

.stButton > button:hover,
.stDownloadButton > button:hover {
  border-color: var(--harbor) !important;
  color: var(--harbor) !important;
}

div[data-testid="stHorizontalBlock"] {
  gap: 0.35rem !important;
}

div[data-testid="stHorizontalBlock"] button {
  min-height: 2rem !important;
  padding: 0.2rem 0.4rem !important;
  font-size: 0.82rem !important;
}

[data-baseweb="select"] > div,
[data-baseweb="input"] > div,
[data-testid="stDateInput"] input {
  border-radius: 2px !important;
  background: var(--slip) !important;
  border-color: var(--rule) !important;
}

[data-testid="stPageLink"] a {
  border-radius: 0 !important;
  border-top: 1px solid var(--rule);
  padding: 0.85rem 0 !important;
  background: transparent !important;
}

[data-testid="stPageLink"]:last-of-type a {
  border-bottom: 1px solid var(--rule);
}

.seal {
  width: 3.25rem;
  height: 3.25rem;
  margin: 0.4rem 0 0.2rem;
  display: grid;
  place-items: center;
  border: 2px solid var(--seal);
  color: var(--seal);
  font-family: "Noto Serif TC", serif;
  font-size: 1.7rem;
  font-weight: 600;
  line-height: 1;
  transform: rotate(-6deg);
}

@media (prefers-reduced-motion: no-preference) {
  .seal {
    animation: stamp 420ms cubic-bezier(.2, .7, .2, 1) both;
  }
}

@keyframes stamp {
  from { transform: rotate(-6deg) scale(1.08); opacity: 0; }
  to { transform: rotate(-6deg) scale(1); opacity: 1; }
}

button:focus-visible,
a:focus-visible,
input:focus-visible,
[role="combobox"]:focus-visible {
  outline: 2px solid var(--harbor) !important;
  outline-offset: 2px !important;
}

@media (prefers-reduced-motion: reduce) {
  .seal { animation: none; }
}
</style>
"""


def apply_theme():
    st.markdown(_CSS, unsafe_allow_html=True)


def style_figure(fig):
    fig.update_layout(
        font=dict(family='"Noto Sans TC", "Microsoft JhengHei", sans-serif', color=INK, size=13),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor=SLIP,
        title_font=dict(family='"Noto Serif TC", serif', size=18, color=INK),
        title_x=0,
        title_xanchor="left",
        legend=dict(orientation="h", yanchor="bottom", y=1.02, x=0, title_text=""),
        margin=dict(t=64, r=16, l=8, b=8),
        hovermode="x unified",
    )
    fig.update_xaxes(showgrid=False, linecolor=RULE, tickfont=dict(color=SLATE))
    fig.update_yaxes(
        gridcolor="#E3E9EE",
        zeroline=True,
        zerolinecolor=INK,
        zerolinewidth=1,
        linecolor=RULE,
        tickfont=dict(color=SLATE),
    )
    return fig

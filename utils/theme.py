import streamlit as st

SURFACES = {
    "bg": "#05080C",
    "panel": "#0A1219",
    "panel_raised": "#0E1A23",
    "panel_inset": "#071016",
    "text": "#E7F6FA",
    "text_dim": "#CCE8F0",
    "text_muted": "#8FB4C0",
    "text_faint": "#6A8A95",
    "alarm": "#FF4D5A",
}

PALETTES = {
    "cyan": {
        "signal": "#3CD8F0",
        "hot": "#A8F2FF",
        "deep": "#147A92",
        "ink": "#041016",
        "a08": "rgba(60, 216, 240, 0.08)",
        "a16": "rgba(60, 216, 240, 0.16)",
        "a35": "rgba(60, 216, 240, 0.35)",
        "edge_hot": "rgba(60, 216, 240, 0.55)",
        "glow": "rgba(60, 216, 240, 0.45)",
        "disc": "rgba(60, 216, 240, 0.22)",
        "attn": "#FFB53A",
        "attn_deep": "#C47A12",
        "edge": "#1D3A48",
    },
    "blue": {
        "signal": "#4C8DFF",
        "hot": "#D6E6FF",
        "deep": "#1E4FA8",
        "ink": "#04101C",
        "a08": "rgba(76, 141, 255, 0.08)",
        "a16": "rgba(76, 141, 255, 0.16)",
        "a35": "rgba(76, 141, 255, 0.35)",
        "edge_hot": "rgba(76, 141, 255, 0.55)",
        "glow": "rgba(76, 141, 255, 0.45)",
        "disc": "rgba(76, 141, 255, 0.22)",
        "attn": "#FFB53A",
        "attn_deep": "#C47A12",
        "edge": "#1D3A48",
    },
    "ember": {
        "signal": "#FFB53A",
        "hot": "#FFE3A3",
        "deep": "#8A5A10",
        "ink": "#1A1204",
        "a08": "rgba(255, 181, 58, 0.08)",
        "a16": "rgba(255, 181, 58, 0.16)",
        "a35": "rgba(255, 181, 58, 0.35)",
        "edge_hot": "rgba(255, 181, 58, 0.55)",
        "glow": "rgba(255, 181, 58, 0.40)",
        "disc": "rgba(255, 181, 58, 0.22)",
        "attn": "#FF6A3D",
        "attn_deep": "#C2410C",
        "edge": "#1D3A48",
    },
    "ice": {
        "signal": "#D7F6FF",
        "hot": "#FFFFFF",
        "deep": "#7FA8B8",
        "ink": "#071016",
        "a08": "rgba(215, 246, 255, 0.08)",
        "a16": "rgba(215, 246, 255, 0.14)",
        "a35": "rgba(215, 246, 255, 0.32)",
        "edge_hot": "rgba(215, 246, 255, 0.55)",
        "glow": "rgba(215, 246, 255, 0.35)",
        "disc": "rgba(215, 246, 255, 0.16)",
        "attn": "#FFB53A",
        "attn_deep": "#C47A12",
        "edge": "rgba(215, 246, 255, 0.22)",
    },
}

INSTITUTION_COLORS = {}


def active_palette():
    raw = st.query_params.get("palette", "")
    if isinstance(raw, list):
        raw = raw[0] if raw else ""
    raw = str(raw).lower()
    if raw in PALETTES:
        st.session_state.palette = raw
        return raw
    saved = st.session_state.get("palette", "cyan")
    return saved if saved in PALETTES else "cyan"


def palette_tokens(name=None):
    name = name or active_palette()
    if name not in PALETTES:
        name = "cyan"
    return name, PALETTES[name]


def _root(name):
    p = PALETTES[name]
    s = SURFACES
    return f"""
:root {{
  --bg: {s["bg"]};
  --panel: {s["panel"]};
  --panel-raised: {s["panel_raised"]};
  --panel-inset: {s["panel_inset"]};
  --edge: {p["edge"]};
  --edge-soft: rgba(61, 160, 184, 0.16);
  --edge-hot: {p["edge_hot"]};
  --signal: {p["signal"]};
  --signal-hot: {p["hot"]};
  --signal-deep: {p["deep"]};
  --signal-ink: {p["ink"]};
  --signal-08: {p["a08"]};
  --signal-16: {p["a16"]};
  --signal-35: {p["a35"]};
  --core-glow: {p["glow"]};
  --disc: {p["disc"]};
  --attn: {p["attn"]};
  --attn-deep: {p["attn_deep"]};
  --alarm: {s["alarm"]};
  --text: {s["text"]};
  --text-dim: {s["text_dim"]};
  --text-muted: {s["text_muted"]};
  --text-faint: {s["text_faint"]};
  --font-display: "Rajdhani", "Segoe UI", "Microsoft JhengHei", sans-serif;
  --font-mono: "Share Tech Mono", "IBM Plex Mono", ui-monospace, monospace;
  --chamfer: 10px;
  --chamfer-sm: 6px;
}}
"""


_CSS = """
@import url('https://fonts.googleapis.com/css2?family=Rajdhani:wght@500;600&family=Share+Tech+Mono&display=swap');

html, body, [class*="css"] {
  font-family: var(--font-display);
  color: var(--text);
  background: var(--bg);
}

.stApp {
  background-color: var(--bg);
  background-image:
    linear-gradient(rgba(120, 180, 200, 0.045) 1px, transparent 1px),
    linear-gradient(90deg, rgba(120, 180, 200, 0.045) 1px, transparent 1px);
  background-size: 48px 48px, 48px 48px;
  background-position: center top;
  color: var(--text);
}

.stApp::before {
  content: "";
  pointer-events: none;
  position: fixed;
  inset: 0;
  background: radial-gradient(ellipse at center, transparent 55%, rgba(0, 0, 0, 0.45) 100%);
  z-index: 0;
}

[data-testid="stHeader"],
[data-testid="stDecoration"],
[data-testid="stToolbar"],
[data-testid="stSidebar"],
[data-testid="stSidebarCollapsedControl"],
#MainMenu,
footer,
[data-testid="stStatusWidget"] {
  color: var(--text-faint) !important;
  background: transparent !important;
}

[data-testid="stAppViewContainer"],
[data-testid="stMain"],
.main {
  background: transparent;
}

[data-testid="stMainBlockContainer"],
.block-container {
  max-width: none !important;
  padding: 8px 16px 12px !important;
  position: relative;
  z-index: 1;
}

@media (min-width: 1440px) {
  [data-testid="stMainBlockContainer"],
  .block-container {
    padding-left: 20px !important;
    padding-right: 20px !important;
  }
}

[data-testid="stHtml"] {
  width: 100%;
}

h1, h2, h3, [data-testid="stHeading"] h1,
[data-testid="stHeading"] h2,
[data-testid="stHeading"] h3 {
  font-family: var(--font-display) !important;
  color: var(--text) !important;
  font-weight: 600 !important;
  letter-spacing: 0.14em;
  text-transform: uppercase;
}

[data-testid="stWidgetLabel"] p,
[data-testid="stWidgetLabel"] label {
  font-family: var(--font-display) !important;
  font-size: 10px !important;
  line-height: 14px !important;
  letter-spacing: 0.16em !important;
  text-transform: uppercase;
  color: var(--text-faint) !important;
  font-weight: 600 !important;
}

[data-testid="stCaptionContainer"],
[data-testid="stCaptionContainer"] p {
  color: var(--text-muted) !important;
  font-family: var(--font-display) !important;
}

.stButton > button,
.stDownloadButton > button,
[data-testid="stBaseButton-secondary"],
[data-testid="stBaseButton-primary"] {
  border-radius: 0 !important;
  clip-path: polygon(
    var(--chamfer-sm) 0, calc(100% - var(--chamfer-sm)) 0, 100% var(--chamfer-sm),
    100% calc(100% - var(--chamfer-sm)), calc(100% - var(--chamfer-sm)) 100%,
    var(--chamfer-sm) 100%, 0 calc(100% - var(--chamfer-sm)), 0 var(--chamfer-sm)
  );
  background: var(--panel-raised) !important;
  color: var(--text-dim) !important;
  border: 1px solid var(--edge) !important;
  font-family: var(--font-display) !important;
  font-weight: 600 !important;
  font-size: 10px !important;
  letter-spacing: 0.16em !important;
  text-transform: uppercase;
  box-shadow: none !important;
  min-height: 28px !important;
  padding: 0 12px !important;
}

[data-testid="stBaseButton-primary"],
.stButton > button[kind="primary"] {
  background: var(--signal) !important;
  color: var(--signal-ink) !important;
  border: none !important;
}

.stButton > button:hover,
.stDownloadButton > button:hover {
  border-color: var(--edge-hot) !important;
  color: var(--text) !important;
}

[data-testid="stBaseButton-primary"]:hover,
.stButton > button[kind="primary"]:hover {
  background: color-mix(in srgb, var(--signal-hot) 20%, var(--signal)) !important;
  color: var(--signal-ink) !important;
}

[data-baseweb="select"] > div,
[data-baseweb="input"] > div,
[data-testid="stDateInput"] input,
[data-testid="stTextInput"] input {
  border-radius: 0 !important;
  background: var(--panel-inset) !important;
  border-color: var(--edge) !important;
  color: var(--text) !important;
  font-family: var(--font-mono) !important;
  font-size: 13px !important;
  box-shadow: none !important;
}

[data-baseweb="tag"] {
  background: var(--signal-08) !important;
  border: 1px solid var(--edge) !important;
  border-radius: 0 !important;
  color: var(--signal) !important;
  font-family: var(--font-display) !important;
  letter-spacing: 0.08em;
}

[data-baseweb="popover"],
[data-baseweb="menu"],
[role="listbox"] {
  background: var(--panel) !important;
  border: 1px solid var(--edge) !important;
  color: var(--text) !important;
}

div[data-testid="stHorizontalBlock"] {
  gap: 12px !important;
}

.st-key-controls,
.st-key-chart,
.st-key-side,
.st-key-header {
  background:
    linear-gradient(135deg, transparent 9px, var(--edge) 9px, var(--edge) 10px, var(--panel) 10px) top left / 51% 51% no-repeat,
    linear-gradient(225deg, transparent 9px, var(--edge) 9px, var(--edge) 10px, var(--panel) 10px) top right / 51% 51% no-repeat,
    linear-gradient(315deg, transparent 9px, var(--edge) 9px, var(--edge) 10px, var(--panel) 10px) bottom right / 51% 51% no-repeat,
    linear-gradient(45deg, transparent 9px, var(--edge) 9px, var(--edge) 10px, var(--panel) 10px) bottom left / 51% 51% no-repeat;
  padding: 16px !important;
  color: var(--text);
}

.st-key-controls:hover,
.st-key-chart:hover,
.st-key-side:hover {
  background:
    linear-gradient(135deg, transparent 9px, var(--edge-hot) 9px, var(--edge-hot) 10px, var(--panel) 10px) top left / 51% 51% no-repeat,
    linear-gradient(225deg, transparent 9px, var(--edge-hot) 9px, var(--edge-hot) 10px, var(--panel) 10px) top right / 51% 51% no-repeat,
    linear-gradient(315deg, transparent 9px, var(--edge-hot) 9px, var(--edge-hot) 10px, var(--panel) 10px) bottom right / 51% 51% no-repeat,
    linear-gradient(45deg, transparent 9px, var(--edge-hot) 9px, var(--edge-hot) 10px, var(--panel) 10px) bottom left / 51% 51% no-repeat;
}

button:focus-visible,
a:focus-visible,
input:focus-visible,
[role="combobox"]:focus-visible,
.core-btn:focus-visible {
  outline: 1px solid var(--signal-hot) !important;
  outline-offset: 2px !important;
}

.sr {
  position: absolute;
  width: 1px;
  height: 1px;
  padding: 0;
  margin: -1px;
  overflow: hidden;
  clip: rect(0, 0, 0, 0);
  border: 0;
}

.deck {
  position: relative;
  display: grid;
  grid-template-columns: 300px minmax(480px, 1fr) 320px;
  gap: 12px;
  align-items: stretch;
  min-height: calc(100vh - 28px);
}

.rail {
  display: flex;
  flex-direction: column;
  gap: 12px;
  min-width: 0;
}

.center-col {
  position: relative;
  display: flex;
  flex-direction: column;
  min-width: 0;
  min-height: 640px;
}

.topbar {
  grid-column: 1 / -1;
  height: 56px;
  display: grid;
  grid-template-columns: 168px minmax(0, 1fr) auto auto;
  align-items: center;
  gap: 12px;
  border-bottom: 1px solid var(--edge);
}

.mark-name {
  font-size: 13px;
  line-height: 16px;
  letter-spacing: 0.08em;
  font-weight: 600;
  color: var(--text);
}

.mark-sub {
  color: var(--text-muted);
  font-size: 12px;
  line-height: 16px;
  font-weight: 500;
}

.nav {
  display: flex;
  align-items: center;
  gap: 4px;
  min-width: 0;
}

.nav-link {
  color: var(--text-muted);
  text-decoration: none;
  font-size: 13px;
  line-height: 16px;
  letter-spacing: 0.08em;
  font-weight: 600;
  display: inline-flex;
  align-items: center;
  gap: 8px;
  padding: 8px 8px 10px;
  position: relative;
  white-space: nowrap;
}

.nav-link svg {
  stroke: currentColor;
  fill: none;
  stroke-width: 1.4;
}

.nav-link.active {
  color: var(--text);
}

.nav-link.active svg {
  stroke: var(--signal);
}

.nav-link.active::after {
  content: "";
  position: absolute;
  left: 8px;
  right: 8px;
  bottom: 0;
  height: 2px;
  background: var(--signal);
}

.st-key-topbar {
  border-bottom: 1px solid var(--edge);
  margin-bottom: 12px;
  height: 56px;
  overflow: hidden;
}
.st-key-topbar [data-testid="stVerticalBlock"],
.st-key-topbar [data-testid="stHorizontalBlock"] {
  gap: 0 !important;
}
.st-key-topbar [data-testid="stElementContainer"],
.st-key-topbar [data-testid="stButton"] {
  margin: 0 !important;
  padding: 0 !important;
  min-height: 0 !important;
}
.st-key-topbar [data-testid="stColumn"]:nth-child(2) [data-testid="stHorizontalBlock"] {
  width: max-content !important;
  flex: 0 0 auto !important;
  gap: 4px !important;
}
.st-key-topbar [data-testid="stColumn"]:nth-child(2) [data-testid="stColumn"] {
  width: auto !important;
  flex: 0 0 auto !important;
}

.st-key-topbar [data-testid="stPageLink"] a,
.st-key-topbar [data-testid="stPageLink"] {
  background: transparent !important;
  border: none !important;
  border-radius: 0 !important;
}

.st-key-topbar [data-testid="stPageLink"] a {
  color: var(--text-muted) !important;
  font-family: var(--font-display) !important;
  font-size: 13px !important;
  line-height: 16px !important;
  letter-spacing: 0.08em !important;
  font-weight: 600 !important;
  text-decoration: none !important;
  padding: 8px 8px 10px !important;
}

.st-key-navon [data-testid="stPageLink"] a {
  color: var(--text) !important;
  position: relative;
}

.st-key-navon [data-testid="stPageLink"] a::after {
  content: "";
  position: absolute;
  left: 8px;
  right: 8px;
  bottom: 2px;
  height: 2px;
  background: var(--signal);
}

.st-key-topbar .stButton > button {
  min-height: 18px !important;
  height: 18px !important;
  padding: 0 6px !important;
  letter-spacing: 0.14em !important;
}

.nav-badge {
  color: var(--attn);
  font-family: var(--font-mono);
  font-size: 12px;
  letter-spacing: 0;
  font-variant-numeric: tabular-nums;
}

.palette {
  display: flex;
  align-items: center;
  gap: 8px;
}

.palette-label,
.clock-date,
.panel-h h2,
.chip,
.btn,
.owner,
.foot,
.u-win {
  font-size: 10px;
  line-height: 14px;
  letter-spacing: 0.16em;
  font-weight: 600;
  text-transform: uppercase;
}

.palette-label {
  color: var(--text-faint);
}

.swatch {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  height: 18px;
  padding: 0 6px;
  color: var(--text-faint);
  text-decoration: none;
  font-size: 10px;
  letter-spacing: 0.14em;
  font-weight: 600;
  border: 1px solid transparent;
}

.swatch i {
  width: 8px;
  height: 8px;
  display: inline-block;
}

.swatch-cyan i { background: #3CD8F0; }
.swatch-blue i { background: #4C8DFF; }
.swatch-ember i { background: #FFB53A; }
.swatch-ice i { background: #D7F6FF; }

.swatch.on {
  background: var(--signal);
  color: var(--signal-ink);
  clip-path: polygon(4px 0, calc(100% - 4px) 0, 100% 4px, 100% calc(100% - 4px), calc(100% - 4px) 100%, 4px 100%, 0 calc(100% - 4px), 0 4px);
}

.palette-compact { display: none; }

.clock-block {
  text-align: right;
  min-width: 148px;
}

.clock {
  font-family: var(--font-mono);
  font-variant-numeric: tabular-nums;
  font-size: 18px;
  line-height: 20px;
  letter-spacing: 0.04em;
  color: var(--text-dim);
}

.clock-date {
  color: var(--text-faint);
  letter-spacing: 0.14em;
}

.panel {
  background: var(--panel);
  border: 1px solid var(--edge);
  clip-path: polygon(
    var(--chamfer) 0, calc(100% - var(--chamfer)) 0, 100% var(--chamfer),
    100% calc(100% - var(--chamfer)), calc(100% - var(--chamfer)) 100%,
    var(--chamfer) 100%, 0 calc(100% - var(--chamfer)), 0 var(--chamfer)
  );
  padding: 16px;
  color: var(--text);
  transition: border-color 160ms linear;
}

.panel:hover {
  border-color: var(--edge-hot);
}

.panel-h {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 8px;
  margin-bottom: 12px;
}

.panel-h h2 {
  margin: 0;
  color: var(--text-faint);
  font-weight: 600;
}

.chip {
  height: 18px;
  padding: 0 6px;
  display: inline-flex;
  align-items: center;
  gap: 6px;
  border: 1px solid color-mix(in srgb, var(--chip, var(--signal)) 70%, transparent);
  background: color-mix(in srgb, var(--chip, var(--signal)) 8%, transparent);
  color: var(--chip, var(--signal));
  clip-path: polygon(4px 0, calc(100% - 4px) 0, 100% 4px, 100% calc(100% - 4px), calc(100% - 4px) 100%, 4px 100%, 0 calc(100% - 4px), 0 4px);
  white-space: nowrap;
}

.chip-attn { --chip: var(--attn); }
.chip-alarm { --chip: var(--alarm); }
.chip-faint { --chip: var(--text-faint); color: var(--text-faint); }

.dot {
  width: 6px;
  height: 6px;
  border-radius: 999px;
  background: currentColor;
  animation: live 1.6s ease-in-out infinite;
}

.u-row + .u-row { margin-top: 12px; }

.u-top, .sched, .roster, .act, .desk-row, .stat-row {
  display: grid;
  align-items: center;
  gap: 8px;
}

.u-top {
  grid-template-columns: 1fr auto auto;
  font-size: 13px;
  line-height: 18px;
}

.u-name { font-weight: 600; color: var(--text); }
.u-win, .meta, .note, .foot-note { color: var(--text-faint); }
.u-sub { color: var(--text-faint); font-size: 12px; margin: 2px 0 6px; }

.mono, .meter-value, .act time, .sched time, .age {
  font-family: var(--font-mono);
  font-variant-numeric: tabular-nums;
  font-size: 12px;
  line-height: 16px;
  letter-spacing: 0.02em;
}

.meter-value.on { color: var(--text); }
.meter-value.warn { color: var(--attn); }
.meter-value.bad { color: var(--alarm); }

.meter {
  display: flex;
  align-items: flex-end;
  gap: 2px;
  height: 10px;
}

.tick {
  width: 2px;
  height: 8px;
  background: var(--signal-16);
  display: block;
}

.tick.on { background: var(--signal); }
.tick.attn { background: var(--attn); }
.tick.cap { background: var(--attn); margin-left: 2px; height: 10px; }

.sched {
  grid-template-columns: 48px 1fr auto;
  min-height: 32px;
  padding: 0 8px;
  font-size: 13px;
}

.sched.on {
  background: var(--panel-raised);
  box-shadow: inset 2px 0 0 var(--signal);
}

.sched time { color: var(--text-muted); }
.sched.on time { color: var(--signal); }
.owner { color: var(--text-faint); text-align: right; }

.note {
  margin: 8px 0 0;
  font-size: 12px;
  line-height: 16px;
}

.pulse-top {
  display: grid;
  grid-template-columns: 1fr 108px;
  gap: 8px;
  align-items: end;
}

.metric {
  font-size: 28px;
  line-height: 30px;
  font-weight: 600;
  letter-spacing: -0.02em;
  font-variant-numeric: tabular-nums;
  color: var(--text);
}

.metric span {
  display: block;
  margin-top: 2px;
  color: var(--text-faint);
  font-size: 10px;
  letter-spacing: 0.16em;
  font-weight: 600;
}

.spark {
  width: 100%;
  height: 64px;
  display: block;
}

.spark polyline {
  fill: none;
  stroke: var(--signal);
  stroke-width: 1.5;
}

.spark circle { fill: var(--signal-hot); }

.mini-meter { margin-top: 8px; }
.mini-meter .lab {
  display: flex;
  justify-content: space-between;
  color: var(--text-faint);
  font-size: 10px;
  letter-spacing: 0.16em;
  font-weight: 600;
  margin-bottom: 4px;
}

.pulse-foot {
  margin-top: 10px;
  color: var(--text-muted);
  font-size: 12px;
}

.greeting {
  position: relative;
  z-index: 3;
  text-align: center;
  padding-top: 8px;
}

.greeting h1 {
  margin: 0;
  font-size: 32px;
  line-height: 36px;
  letter-spacing: -0.01em;
  font-weight: 600;
  text-transform: none;
  color: var(--text);
}

.brief {
  margin: 8px auto 0;
  max-width: 460px;
  color: var(--text-dim);
  font-size: 14px;
  line-height: 20px;
  font-weight: 500;
}

.brief .attn { color: var(--attn); }

.core-wrap {
  position: absolute;
  top: 92px;
  bottom: 132px;
  left: 0;
  right: 0;
  display: flex;
  align-items: center;
  justify-content: center;
  z-index: 1;
  pointer-events: none;
}

.core-btn {
  pointer-events: auto;
  width: min(420px, 78%);
  background: none;
  border: 0;
  padding: 0;
  color: inherit;
  cursor: pointer;
}
.reactor {
  position: relative;
  display: block;
  width: 100%;
  aspect-ratio: 1;
}
.reactor-ticks, .reactor-seg, .reactor-dash, .reactor-inner, .reactor-disc {
  position: absolute;
  border-radius: 50%;
}
.reactor-ticks {
  inset: 0;
  background: repeating-conic-gradient(from 0deg, var(--signal-35) 0deg 0.7deg, transparent 0.7deg 5deg);
  -webkit-mask: radial-gradient(circle, transparent 64%, #000 65% 68%, transparent 69%);
  mask: radial-gradient(circle, transparent 64%, #000 65% 68%, transparent 69%);
}
.reactor-seg {
  inset: 9%;
  background: repeating-conic-gradient(var(--signal) 0 37deg, transparent 37deg 45deg, var(--signal-deep) 45deg 82deg, transparent 82deg 90deg);
  -webkit-mask: radial-gradient(circle, transparent 58%, #000 59% 72%, transparent 73%);
  mask: radial-gradient(circle, transparent 58%, #000 59% 72%, transparent 73%);
  animation: spin 80s linear infinite;
}
.reactor-dash {
  inset: 24%;
  border: 2px dashed var(--signal);
  animation: spin 50s linear infinite reverse;
}
.reactor-inner {
  inset: 31%;
  border: 1.5px solid var(--signal-hot);
  opacity: 0.8;
  animation: glow 2.4s ease-in-out infinite alternate;
}
.reactor-disc {
  inset: 36%;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  background: radial-gradient(circle, var(--disc), transparent 70%);
  text-align: center;
}
.reactor-kicker, .reactor-stat {
  font-size: 10px;
  letter-spacing: 0.16em;
  font-weight: 600;
  color: var(--text-faint);
  text-transform: uppercase;
}
.reactor-num {
  font-size: 44px;
  line-height: 1;
  font-weight: 600;
  letter-spacing: -0.03em;
  color: var(--text);
  text-shadow: 0 0 18px var(--core-glow);
  font-variant-numeric: tabular-nums;
}
.reactor-stat .ok { color: var(--signal); }
.reactor-stat .attn { color: var(--attn); }
.orbit { position: absolute; font-size: 10px; letter-spacing: 0.16em; font-weight: 600; color: var(--text-faint); }
.orbit.warn { color: var(--attn); }
.o-n { top: 2%; left: 50%; transform: translate(-50%, 0); }
.o-e { right: 0; top: 50%; transform: translate(0, -50%); }
.o-s { bottom: 4%; left: 50%; transform: translate(-50%, 0); }
.o-w { left: 0; top: 50%; transform: translate(0, -50%); }
.compact-core .core-btn { width: 120px; }
.compact-core .reactor-seg { inset: 2%; }
.compact-core .reactor-dash { inset: 14%; }
.compact-core .reactor-inner { inset: 22%; }
.compact-core .reactor-disc { inset: 18%; padding: 0 2px; }
.compact-core .reactor-num { font-size: 13px; letter-spacing: -0.04em; text-shadow: none; max-width: 100%; }
.compact-core .reactor-kicker, .compact-core .reactor-stat {
  font-size: 7px;
  letter-spacing: 0.04em;
  max-width: 100%;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.core-num {
  font-family: var(--font-display);
  font-weight: 600;
  letter-spacing: -0.03em;
  fill: var(--text);
  text-shadow: 0 0 18px var(--core-glow);
}

.core-label, .orbit {
  font-family: var(--font-display);
  font-size: 10px;
  letter-spacing: 0.16em;
  font-weight: 600;
  fill: var(--text-faint);
}

.orbit.warn { fill: var(--attn); }
.spin-slow, .spin-rev { transform-origin: center; transform-box: fill-box; }
.spin-slow { animation: spin 80s linear infinite; }
.spin-rev { animation: spin 50s linear infinite reverse; }
.inner-ring { animation: glow 2.4s ease-in-out infinite alternate; }

.desks {
  margin-top: auto;
  position: relative;
  z-index: 3;
  width: 100%;
}

.desk-row {
  grid-template-columns: 72px 1fr auto;
  min-height: 56px;
  border-top: 1px solid var(--edge-soft);
  padding: 6px 0;
}

.desk-row:hover { background: var(--panel-raised); }
.desk-name { font-size: 10px; letter-spacing: 0.16em; font-weight: 600; }
.desk-title { font-size: 13px; line-height: 18px; color: var(--text); }
.desk-meta { color: var(--text-muted); }
.desk-meta .warn { color: var(--attn); }
.desk-meta .bad { color: var(--alarm); }

button.btn, button.act, button.core-btn {
  font-family: var(--font-display);
  cursor: pointer;
}
button.act {
  background: none;
  border: 0;
  width: 100%;
  text-align: left;
  padding: 0;
  color: inherit;
}
.btn {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  height: 28px;
  padding: 0 12px;
  text-decoration: none;
  clip-path: polygon(6px 0, calc(100% - 6px) 0, 100% 6px, 100% calc(100% - 6px), calc(100% - 6px) 100%, 6px 100%, 0 calc(100% - 6px), 0 6px);
  margin-left: 8px;
  border: 0;
}
.spark-mount { width: 100%; min-height: 56px; }

.btn.primary { background: var(--signal); color: var(--signal-ink); }
.btn.primary:hover { background: color-mix(in srgb, var(--signal-hot) 20%, var(--signal)); }
.btn.quiet { background: var(--panel-raised); color: var(--text-dim); border: 1px solid var(--edge); }
.btn.text { color: var(--signal); background: none; height: auto; padding: 0; clip-path: none; }
.btn.text:hover { text-decoration: underline; }

.panel-f {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-top: 8px;
  color: var(--text-faint);
  font-size: 12px;
}

.fx-amt {
  font-size: 28px;
  line-height: 30px;
  font-weight: 600;
  letter-spacing: -0.02em;
  font-variant-numeric: tabular-nums;
}

.delta { font-size: 12px; margin: 4px 0 8px; }
.delta.warn { color: var(--attn); }
.delta.mute { color: var(--text-muted); }

.trio {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 8px;
  margin-top: 8px;
}

.trio span { display: block; color: var(--text-faint); font-size: 10px; letter-spacing: 0.14em; font-weight: 600; }
.trio b { font-weight: 400; color: var(--text-dim); }

.roster {
  grid-template-columns: 72px 1fr 88px 36px;
  min-height: 40px;
  font-size: 13px;
}

.roster b { font-weight: 600; }
.roster .role { color: var(--text-muted); white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
.roster .state { text-align: right; font-size: 10px; letter-spacing: 0.14em; font-weight: 600; }
.roster .state.ok { color: var(--signal); }
.roster .state.warn { color: var(--attn); }
.roster .state.bad { color: var(--alarm); }
.roster .state.dim { color: var(--text-faint); }
.age { text-align: right; color: var(--text-faint); }
.roster.on { background: var(--panel-raised); box-shadow: inset 2px 0 0 var(--signal); }

.act {
  grid-template-columns: 64px 64px 1fr;
  min-height: 28px;
  text-decoration: none;
  color: inherit;
}

.act time { color: var(--text-faint); }
.act .who { color: var(--signal); font-size: 10px; letter-spacing: 0.12em; font-weight: 600; }
.act .msg {
  color: var(--text);
  font-size: 13px;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

.hud-foot {
  grid-column: 1 / -1;
  height: 28px;
  display: flex;
  align-items: center;
  gap: 12px;
  color: var(--text-faint);
  font-size: 10px;
  letter-spacing: 0.16em;
  font-weight: 600;
}

.hud-foot .spacer { flex: 1; }
.corner-l {
  width: 12px;
  height: 12px;
  border-left: 1px solid var(--signal);
  border-bottom: 1px solid var(--signal);
}

.leaders {
  position: absolute;
  inset: 0;
  width: 100%;
  height: 100%;
  pointer-events: none;
  z-index: 2;
}

.leaders line, .leaders polyline { fill: none; stroke: var(--signal-35); stroke-width: 1; }
.leaders text { fill: var(--text-faint); font-family: var(--font-display); font-size: 10px; letter-spacing: 0.16em; font-weight: 600; }
.page-head {
  display: grid;
  grid-template-columns: 120px 1fr auto;
  gap: 16px;
  align-items: center;
  margin: 12px 0;
}
.page-head h1 {
  margin: 0;
  font-size: 32px;
  line-height: 36px;
  letter-spacing: -0.01em;
  text-transform: none;
}
.page-kicker {
  color: var(--text-faint);
  font-size: 10px;
  letter-spacing: 0.16em;
  font-weight: 600;
}
.page-status { color: var(--text-dim); font-size: 14px; line-height: 20px; font-weight: 500; }
.compact-core { width: 120px; height: 120px; }
.compact-core .core-num { font-size: 18px; }
.section-title {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 12px;
}
.section-title h2 {
  margin: 0;
  color: var(--text-faint);
  font-size: 12px;
  letter-spacing: 0.14em;
}

@keyframes spin { to { transform: rotate(360deg); } }
@keyframes glow { from { opacity: 0.45; } to { opacity: 0.9; } }
@keyframes live { from { opacity: 0.35; } to { opacity: 1; } }

@media (max-width: 1100px) {
  .deck { grid-template-columns: 1fr; min-height: 0; }
  .center-col { min-height: 0; }
  .core-wrap {
    position: relative;
    top: auto;
    bottom: auto;
    width: 220px;
    margin: 8px auto;
  }
  .core-btn { width: 220px; }
  .desks { margin-top: 0; }
  .leaders { display: none; }
  .page-head { grid-template-columns: 88px 1fr; }
}

@media (max-width: 720px) {
  .topbar { grid-template-columns: 1fr auto; height: auto; min-height: 56px; padding: 8px 0; }
  .nav, .palette { display: none; }
  .palette-compact { display: block; justify-self: end; }
  .palette-compact summary { color: var(--text-faint); font-size: 10px; letter-spacing: 0.14em; cursor: pointer; }
  .btn { min-height: 44px; }
  .page-head h1 { font-size: 26px; }
}

@media (prefers-reduced-motion: reduce) {
  .reactor-seg, .reactor-dash, .reactor-inner, .dot { animation: none; }
}

@media (prefers-reduced-transparency: reduce) {
  .stApp::before { display: none; }
}
"""


def apply_theme():
    name, _ = palette_tokens()
    st.markdown(f"<style>{_root(name)}{_CSS}</style>", unsafe_allow_html=True)
    st.html(
        f"""
<script>
(function () {{
  const allowed = {{cyan:1, blue:1, ember:1, ice:1}};
  localStorage.setItem("taifex-palette", "{name}");
  const params = new URLSearchParams(location.search);
  const path = location.pathname;
  if ((path === "/" || path === "") && !params.get("palette")) {{
    const saved = localStorage.getItem("taifex-palette");
    if (saved && allowed[saved] && saved !== "cyan") {{
      params.set("palette", saved);
      location.replace("/?" + params.toString());
    }}
  }}
  let lastMinute = "";
  let sparked = false;
  function tick() {{
    const clock = document.getElementById("hud-clock");
    const date = document.getElementById("hud-date");
    const aria = document.getElementById("hud-clock-aria");
    const now = new Date();
    if (clock) {{
      clock.textContent = new Intl.DateTimeFormat("en-GB", {{
        hour: "2-digit", minute: "2-digit", second: "2-digit", hourCycle: "h23"
      }}).format(now);
    }}
    if (date) {{
      const parts = new Intl.DateTimeFormat("en-GB", {{
        weekday: "short", day: "numeric", month: "short", year: "numeric", timeZoneName: "short"
      }}).formatToParts(now);
      const get = (t) => (parts.find((p) => p.type === t) || {{}}).value || "";
      date.textContent = (get("weekday") + " " + get("day") + " " + get("month") + " " + get("year") + " " + get("timeZoneName")).toUpperCase();
    }}
    const greet = document.getElementById("greeting");
    if (greet) {{
      const h = now.getHours();
      greet.textContent = "Good " + (h < 12 ? "morning" : h < 18 ? "afternoon" : "evening") + ", sir.";
    }}
    const minute = now.getHours() + ":" + now.getMinutes();
    if (aria && minute !== lastMinute) {{
      lastMinute = minute;
      aria.textContent = (clock ? clock.textContent.slice(0, 5) : "") + " " + (date ? date.textContent : "");
    }}
  }}
  tick();
  setInterval(tick, 1000);
  const boot = setInterval(() => {{
    tick();
    if (!sparked && document.querySelector(".spark-mount")) {{
      sparked = true;
      drawSparks();
      wire();
    }}
    if (sparked) clearInterval(boot);
  }}, 300);
  const ns = "http://www.w3.org/2000/svg";
  function drawSparks() {{
  document.querySelectorAll(".spark-mount").forEach((el) => {{
    if (el.querySelector("svg")) return;
    const nums = (el.dataset.points || "").split(",").map(Number).filter((n) => !Number.isNaN(n));
    const w = Number(el.dataset.w || 108), h = Number(el.dataset.h || 64);
    const svg = document.createElementNS(ns, "svg");
    svg.setAttribute("class", "spark");
    svg.setAttribute("viewBox", "0 0 " + w + " " + h);
    if (nums.length > 1) {{
      const lo = Math.min.apply(null, nums), hi = Math.max.apply(null, nums), span = (hi - lo) || 1;
      const poly = document.createElementNS(ns, "polyline");
      poly.setAttribute("points", nums.map((v, i) => {{
        const x = i * (w / (nums.length - 1));
        const y = h - 4 - ((v - lo) / span) * (h - 8);
        return x.toFixed(1) + "," + y.toFixed(1);
      }}).join(" "));
      svg.appendChild(poly);
      const last = nums.length - 1;
      const cx = last * (w / last);
      const cy = h - 4 - ((nums[last] - lo) / span) * (h - 8);
      const dot = document.createElementNS(ns, "circle");
      dot.setAttribute("cx", cx.toFixed(1));
      dot.setAttribute("cy", cy.toFixed(1));
      dot.setAttribute("r", "3");
      svg.appendChild(dot);
    }}
    el.appendChild(svg);
  }});
  }}
  function wire() {{
  document.querySelectorAll("[data-go]").forEach((btn) => {{
    btn.addEventListener("click", () => {{
      const key = btn.getAttribute("data-go");
      const link = Array.from(document.querySelectorAll("a")).find((a) => (a.getAttribute("href") || "").indexOf(key) !== -1);
      if (link) link.click();
    }});
  }});
  const core = document.querySelector(".core-btn");
  if (core) {{
    core.addEventListener("click", () => {{
      document.querySelectorAll("[data-roll]").forEach((row) => row.classList.add("on"));
    }});
  }}
  }}
}})();
</script>
        """,
        unsafe_allow_javascript=True,
    )


def style_figure(fig, name=None):
    name, p = palette_tokens(name)
    fig.update_layout(
        font=dict(family="Rajdhani, Segoe UI, Microsoft JhengHei, sans-serif", color=SURFACES["text"], size=13),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor=SURFACES["panel"],
        title_text="",
        legend=dict(
            orientation="h",
            yanchor="bottom",
            y=1.02,
            x=0,
            font=dict(family="Rajdhani, Segoe UI, sans-serif", color=SURFACES["text_muted"], size=12),
            title_text="",
        ),
        margin=dict(t=36, r=8, l=8, b=8),
        hovermode="x unified",
        hoverlabel=dict(
            bgcolor=SURFACES["panel_raised"],
            bordercolor=p["edge"],
            font=dict(family="Share Tech Mono, ui-monospace, monospace", color=SURFACES["text"], size=12),
        ),
        height=520,
    )
    fig.update_xaxes(
        showgrid=False,
        linecolor=p["edge"],
        tickfont=dict(family="Share Tech Mono, ui-monospace, monospace", color=SURFACES["text_muted"], size=11),
    )
    fig.update_yaxes(
        gridcolor=p["a16"],
        zeroline=True,
        zerolinecolor=p["a35"],
        zerolinewidth=1,
        linecolor=p["edge"],
        tickfont=dict(family="Share Tech Mono, ui-monospace, monospace", color=SURFACES["text_muted"], size=11),
    )
    return fig

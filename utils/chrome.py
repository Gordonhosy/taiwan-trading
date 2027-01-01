import html
import math

SECTIONS = (
    ("OVERVIEW", "/", "overview"),
    ("FUTURES", "/futures", "futures"),
    ("USD/TWD", "/usdtwd", "fx"),
)

ICONS = {
    "overview": '<svg width="14" height="14" viewBox="0 0 14 14" aria-hidden="true"><circle cx="7" cy="7" r="5.2"/><circle cx="7" cy="7" r="1.4"/></svg>',
    "futures": '<svg width="14" height="14" viewBox="0 0 14 14" aria-hidden="true"><path d="M2 11 V7 M6 11 V3 M10 11 V5 M12 11 H1"/></svg>',
    "fx": '<svg width="14" height="14" viewBox="0 0 14 14" aria-hidden="true"><path d="M1 10 L4 6 L7 8 L12 3"/></svg>',
}


def href(path, palette):
    if path == "/":
        return f"/?palette={palette}"
    return f"{path}?palette={palette}"


def esc(value):
    return html.escape("" if value is None else str(value))


def chip(text, kind="signal", live=False):
    dot = '<i class="dot"></i>' if live else ""
    return f'<span class="chip chip-{kind}">{dot}{esc(text)}</span>'


def meter(score, threshold=80, ticks=24, cap=False):
    score = 0 if score is None else max(0, min(100, float(score)))
    filled = int(round(ticks * score / 100))
    cut = int(round(ticks * threshold / 100))
    parts = []
    for i in range(ticks):
        if i < filled and i >= cut:
            cls = "tick attn"
        elif i < filled:
            cls = "tick on"
        else:
            cls = "tick"
        parts.append(f'<i class="{cls}"></i>')
    if cap:
        parts.append('<i class="tick cap" aria-hidden="true"></i>')
    return f'<div class="meter" aria-hidden="true">{"".join(parts)}</div>'


def sparkline(values, width=108, height=64):
    clean = [float(v) for v in values if v is not None and v == v]
    payload = ",".join(f"{v:.4f}" for v in clean)
    return f'<div class="spark-mount" data-points="{payload}" data-w="{width}" data-h="{height}"></div>'


def _arc(cx, cy, r, a0, a1):
    def pt(deg):
        rad = math.radians(deg - 90)
        return cx + r * math.cos(rad), cy + r * math.sin(rad)

    x0, y0 = pt(a0)
    x1, y1 = pt(a1)
    large = 1 if (a1 - a0) % 360 > 180 else 0
    return f"M {x0:.2f} {y0:.2f} A {r:.2f} {r:.2f} 0 {large} 1 {x1:.2f} {y1:.2f}"


def core_mount(value, label, status_left, status_right, captions, aria, compact=False):
    spots = ("o-n", "o-e", "o-s", "o-w")
    orbits = []
    if not compact:
        for cap, spot in zip(captions[:4], spots):
            cls = "orbit warn" if cap.get("warn") else "orbit"
            orbits.append(f'<span class="{cls} {spot}">{esc(cap.get("name", ""))}</span>')
    right = f'<span class="attn"> {esc(status_right)}</span>' if status_right else ""
    return f"""
<button class="core-btn" type="button" aria-label="{esc(aria)}">
  <span class="reactor">
    <span class="reactor-ticks"></span>
    <span class="reactor-seg"></span>
    <span class="reactor-dash"></span>
    <span class="reactor-inner"></span>
    <span class="reactor-disc">
      <span class="reactor-kicker">{esc(label)}</span>
      <span class="reactor-num">{esc(value)}</span>
      <span class="reactor-stat"><span class="ok">{esc(status_left)}</span>{right}</span>
    </span>
    {"".join(orbits)}
  </span>
</button>
"""


def topbar(active, palette, badges=None):
    badges = badges or {}
    links = []
    for label, path, icon in SECTIONS:
        cls = "nav-link active" if label == active else "nav-link"
        badge = badges.get(label)
        badge_html = f'<span class="nav-badge">{esc(badge)}</span>' if badge else ""
        links.append(
            f'<a class="{cls}" href="{href(path, palette)}">{ICONS[icon]}<span>{label}</span>{badge_html}</a>'
        )
    swatches = []
    for name in ("cyan", "blue", "ember", "ice"):
        on = " on" if name == palette else ""
        square = "" if name == palette else "<i></i>"
        swatches.append(
            f'<a class="swatch swatch-{name}{on}" href="?palette={name}">{square}{name.upper()}</a>'
        )
    return f"""
<header class="topbar">
  <div class="mark">
    <div class="mark-name">TAIFEX DESK</div>
    <div class="mark-sub">2 series live</div>
  </div>
  <nav class="nav" aria-label="Sections">{"".join(links)}</nav>
  <div class="palette">
    <span class="palette-label">Palette</span>
    {"".join(swatches)}
  </div>
  <div class="clock-block">
    <div id="hud-clock" class="clock" aria-hidden="true">--:--:--</div>
    <div id="hud-date" class="clock-date" aria-hidden="true">---</div>
    <span id="hud-clock-aria" class="sr" role="timer"></span>
  </div>
</header>
"""


def footer(section, left, right):
    return f"""
<footer class="hud-foot">
  <span class="corner-l" aria-hidden="true"></span>
  <span>{esc(section)}</span>
  <span>{esc(left)}</span>
  <span class="spacer"></span>
  <span>{esc(right)}</span>
  <span>S3 NODE</span>
</footer>
"""


def panel(title, chip_html, body, lead=None, label=None):
    lead_attr = ""
    if lead:
        lead_attr = f' data-lead="{esc(lead)}" data-label="{esc(label or title)}"'
    return f'<section class="panel"{lead_attr}><header class="panel-h"><h2>{esc(title)}</h2>{chip_html}</header>{body}</section>'


def render_bar(active):
    import streamlit as st
    from utils.theme import active_palette, PALETTES

    palette = active_palette()
    with st.container(key="topbar"):
        mark, nav, colors, clock = st.columns([1.15, 3.1, 2.4, 1.15], vertical_alignment="center")
        with mark:
            st.html('<div class="mark"><div class="mark-name">TAIFEX DESK</div><div class="mark-sub">2 series live</div></div>')
        with nav:
            slots = st.columns(3)
            pages = (
                ("OVERVIEW", "pages/0_Main_Page.py"),
                ("FUTURES", "pages/1_Futures.py"),
                ("USD/TWD", "pages/2_USDTWD.py"),
            )
            for slot, (label, path) in zip(slots, pages):
                with slot:
                    with st.container(key="navon" if label == active else f"nav-{label.lower()}"):
                        st.page_link(path, label=label)
        with colors:
            bits = st.columns([1.15, 1, 1, 1.2, 0.75], vertical_alignment="center")
            with bits[0]:
                st.html('<span class="palette-label">Palette</span>')
            for chip_col, name in zip(bits[1:], PALETTES):
                with chip_col:
                    kind = "primary" if name == palette else "secondary"
                    if chip_col.button(name.upper(), key=f"pal-{name}", type=kind):
                        st.session_state.palette = name
                        st.query_params["palette"] = name
                        st.rerun()
        with clock:
            st.html(
                """
<div class="clock-block">
  <div id="hud-clock" class="clock" aria-hidden="true">--:--:--</div>
  <div id="hud-date" class="clock-date" aria-hidden="true">---</div>
  <span id="hud-clock-aria" class="sr" role="timer"></span>
</div>
"""
            )


def shell_script():
    return """
<script>
(function () {
  const clock = document.getElementById("hud-clock");
  const date = document.getElementById("hud-date");
  const aria = document.getElementById("hud-clock-aria");
  let lastMinute = "";
  function tick() {
    const now = new Date();
    if (clock) {
      clock.textContent = new Intl.DateTimeFormat("en-GB", {
        hour: "2-digit", minute: "2-digit", second: "2-digit", hourCycle: "h23"
      }).format(now);
    }
    if (date) {
      const parts = new Intl.DateTimeFormat("en-GB", {
        weekday: "short", day: "numeric", month: "short", year: "numeric", timeZoneName: "short"
      }).formatToParts(now);
      const get = (t) => (parts.find(p => p.type === t) || {}).value || "";
      date.textContent = (get("weekday") + " " + get("day") + " " + get("month") + " " + get("year") + " " + get("timeZoneName")).toUpperCase();
    }
    const greet = document.getElementById("greeting");
    if (greet) {
      const h = now.getHours();
      const adj = h < 12 ? "morning" : h < 18 ? "afternoon" : "evening";
      greet.textContent = "Good " + adj + ", sir.";
    }
    const minute = now.getHours() + ":" + now.getMinutes();
    if (aria && minute !== lastMinute) {
      lastMinute = minute;
      aria.textContent = (clock ? clock.textContent.slice(0, 5) : "") + " " + (date ? date.textContent : "");
    }
  }
  tick();
  setInterval(tick, 1000);

  function arc(cx, cy, r, a0, a1) {
    const pt = (deg) => {
      const rad = (deg - 90) * Math.PI / 180;
      return [cx + r * Math.cos(rad), cy + r * Math.sin(rad)];
    };
    const p0 = pt(a0), p1 = pt(a1);
    const large = ((a1 - a0) % 360) > 180 ? 1 : 0;
    return "M " + p0[0].toFixed(2) + " " + p0[1].toFixed(2) + " A " + r + " " + r + " 0 " + large + " 1 " + p1[0].toFixed(2) + " " + p1[1].toFixed(2);
  }
  document.querySelectorAll(".core-btn").forEach((btn, idx) => {
    if (btn.querySelector("svg")) return;
    const compact = btn.dataset.compact === "1";
    const size = compact ? 200 : 520;
    const cx = size / 2, cy = size / 2;
    const tickR = size * 0.44, segR = size * 0.38, dashR = size * 0.31, innerR = size * 0.25, discR = size * 0.20;
    const ns = "http://www.w3.org/2000/svg";
    const svg = document.createElementNS(ns, "svg");
    svg.setAttribute("viewBox", "0 0 " + size + " " + size);
    svg.setAttribute("aria-hidden", "true");
    let ticks = "";
    for (let i = 0; i < 72; i++) {
      const ang = (i * 5 - 90) * Math.PI / 180;
      const inner = (i % 2 === 0 ? 8 : 4) * size / 520;
      const x1 = cx + Math.cos(ang) * tickR, y1 = cy + Math.sin(ang) * tickR;
      const x2 = cx + Math.cos(ang) * (tickR - inner), y2 = cy + Math.sin(ang) * (tickR - inner);
      ticks += '<line x1="'+x1.toFixed(1)+'" y1="'+y1.toFixed(1)+'" x2="'+x2.toFixed(1)+'" y2="'+y2.toFixed(1)+'" stroke="var(--signal-35)" stroke-width="1"/>';
    }
    const caps = (btn.dataset.caps || "").split("|").filter(Boolean);
    const warn = (btn.dataset.warn || "").split("|");
    let arcs = "";
    for (let i = 0; i < 8; i++) {
      const a0 = i * 45;
      let tone = i % 2 === 0 ? "var(--signal)" : "var(--signal-deep)";
      arcs += '<path d="'+arc(cx, cy, segR, a0, a0 + 37)+'" fill="none" stroke="'+tone+'" stroke-width="'+(compact ? 8 : 14)+'"/>';
    }
    let orbits = "";
    if (!compact) {
      [0, 90, 180, 270].forEach((deg, i) => {
        if (!caps[i]) return;
        const rad = (deg - 90) * Math.PI / 180;
        const x = cx + Math.cos(rad) * (tickR + 18);
        const y = cy + Math.sin(rad) * (tickR + 18);
        const cls = warn[i] === "1" ? "orbit warn" : "orbit";
        orbits += '<text class="'+cls+'" x="'+x.toFixed(1)+'" y="'+y.toFixed(1)+'" text-anchor="middle">'+caps[i]+'</text>';
      });
    }
    const gid = "coregrad" + idx;
    const numSize = compact ? 22 : 44;
    const labelY = cy - (compact ? 18 : 28);
    const numY = cy + (compact ? 8 : 14);
    const statY = cy + (compact ? 24 : 36);
    const right = btn.dataset.right ? '<tspan fill="var(--attn)">  '+btn.dataset.right+'</tspan>' : "";
    svg.innerHTML = '<defs><radialGradient id="'+gid+'" cx="50%" cy="50%" r="70%"><stop offset="0%" stop-color="var(--disc)"/><stop offset="70%" stop-color="rgba(5,8,12,0)"/></radialGradient></defs>'
      + '<g>'+ticks+'</g><g class="spin-slow">'+arcs+'</g>'
      + '<circle class="spin-rev" cx="'+cx+'" cy="'+cy+'" r="'+dashR+'" fill="none" stroke="var(--signal)" stroke-width="2" stroke-dasharray="2 6"/>'
      + '<circle class="inner-ring" cx="'+cx+'" cy="'+cy+'" r="'+innerR+'" fill="none" stroke="var(--signal-hot)" stroke-width="1.5" opacity="0.8"/>'
      + '<circle cx="'+cx+'" cy="'+cy+'" r="'+discR+'" fill="url(#'+gid+')"/>'
      + '<text class="core-label" x="'+cx+'" y="'+labelY+'" text-anchor="middle">'+btn.dataset.label+'</text>'
      + '<text class="core-num" x="'+cx+'" y="'+numY+'" text-anchor="middle" font-size="'+numSize+'">'+btn.dataset.value+'</text>'
      + '<text class="core-label" x="'+cx+'" y="'+statY+'" text-anchor="middle"><tspan fill="var(--signal)">'+btn.dataset.left+'</tspan>'+right+'</text>'
      + orbits;
    btn.appendChild(svg);
  });
  document.querySelectorAll(".spark-mount").forEach((el) => {
    if (el.querySelector("svg")) return;
    const nums = (el.dataset.points || "").split(",").map(Number).filter(n => !Number.isNaN(n));
    const w = Number(el.dataset.w || 108), h = Number(el.dataset.h || 64);
    const ns = "http://www.w3.org/2000/svg";
    const svg = document.createElementNS(ns, "svg");
    svg.setAttribute("class", "spark");
    svg.setAttribute("viewBox", "0 0 " + w + " " + h);
    if (nums.length >= 2) {
      const lo = Math.min(...nums), hi = Math.max(...nums), span = (hi - lo) || 1;
      const pts = nums.map((v, i) => {
        const x = i * (w / (nums.length - 1));
        const y = h - 4 - ((v - lo) / span) * (h - 8);
        return x.toFixed(1) + "," + y.toFixed(1);
      });
      const last = pts[pts.length - 1].split(",");
      svg.innerHTML = '<polyline points="'+pts.join(" ")+'"/><circle cx="'+last[0]+'" cy="'+last[1]+'" r="3"/>';
    }
    el.appendChild(svg);
  });

  const reduce = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  const core = document.querySelector(".core-btn");
  if (core) {
    core.addEventListener("click", () => {
      const rows = Array.from(document.querySelectorAll("[data-roll]"));
      rows.forEach((row, i) => {
        const mark = () => row.classList.add("on");
        if (reduce) mark();
        else setTimeout(mark, i * 120);
      });
    });
  }
  document.querySelectorAll("[data-go]").forEach((btn) => {
    btn.addEventListener("click", () => {
      const key = btn.getAttribute("data-go");
      const link = Array.from(document.querySelectorAll("a")).find((a) => (a.getAttribute("href") || "").indexOf(key) !== -1);
      if (link) link.click();
    });
  });

  function leaders() {
    document.querySelectorAll(".leaders").forEach(n => n.remove());
    if (window.innerWidth < 1100) return;
    const deck = document.querySelector(".deck");
    const ring = document.querySelector(".core-btn");
    if (!deck || !ring) return;
    const svg = document.createElementNS("http://www.w3.org/2000/svg", "svg");
    svg.setAttribute("class", "leaders");
    svg.setAttribute("aria-hidden", "true");
    const dr = deck.getBoundingClientRect();
    svg.setAttribute("viewBox", "0 0 " + dr.width + " " + dr.height);
    const cr = ring.getBoundingClientRect();
    const cx = cr.left - dr.left + cr.width / 2;
    const cy = cr.top - dr.top + cr.height / 2;
    const radius = cr.width / 2 - 8;
    document.querySelectorAll("[data-lead]").forEach(panel => {
      const pr = panel.getBoundingClientRect();
      const side = panel.getAttribute("data-lead");
      const y = pr.top - dr.top + pr.height / 2;
      const x = side === "left" ? pr.right - dr.left : pr.left - dr.left;
      const edgeX = cx + (side === "left" ? -radius : radius);
      const midX = side === "left" ? edgeX - 36 : edgeX + 36;
      const poly = document.createElementNS("http://www.w3.org/2000/svg", "polyline");
      poly.setAttribute("points", x + "," + y + " " + midX + "," + y + " " + edgeX + "," + cy);
      svg.appendChild(poly);
      const sq = document.createElementNS("http://www.w3.org/2000/svg", "rect");
      sq.setAttribute("x", edgeX - 2);
      sq.setAttribute("y", cy - 2);
      sq.setAttribute("width", "4");
      sq.setAttribute("height", "4");
      sq.setAttribute("fill", "var(--signal)");
      svg.appendChild(sq);
      const text = document.createElementNS("http://www.w3.org/2000/svg", "text");
      text.setAttribute("x", (x + midX) / 2);
      text.setAttribute("y", y - 6);
      text.setAttribute("text-anchor", "middle");
      text.textContent = (panel.getAttribute("data-label") || "").toUpperCase();
      svg.appendChild(text);
    });
    deck.appendChild(svg);
  }
  requestAnimationFrame(() => requestAnimationFrame(leaders));
  window.addEventListener("resize", leaders);
})();
</script>
"""


def render_overview(model, palette):
    badges = {}
    if model.get("futures_late"):
        badges["FUTURES"] = "1"
    if model.get("fx_late"):
        badges["USD/TWD"] = "1"
    limits_body = []
    for row in model["limits"]:
        tone = "warn" if row["warn"] else "bad" if row["bad"] else "on"
        limits_body.append(
            f"""
<div class="u-row">
  <div class="u-top">
    <span class="u-name">{esc(row["name"])}</span>
    <span class="u-win">{esc(row["window"])}</span>
    <span class="mono meter-value {tone}">{esc(row["value"])}</span>
  </div>
  <div class="u-sub">{esc(row["sub"])}</div>
  {meter(row["score"], cap=True)}
</div>
"""
        )
    book_rows = []
    for row in model["book"]:
        on = " on" if row.get("active") else ""
        book_rows.append(
            f'<div class="sched{on}"><time>{esc(row["time"])}</time><span>{esc(row["name"])}</span><span class="owner">{esc(row["owner"])}</span></div>'
        )
    meters = []
    for row in model["meters"]:
        meters.append(
            f'<div class="mini-meter"><div class="lab"><span>{esc(row["name"])}</span><span class="mono">{esc(row["value"])}</span></div>{meter(row["score"], threshold=100)}</div>'
        )
    desks = []
    for row in model["desks"]:
        tone = "bad" if row["bad"] else "warn" if row["warn"] else ""
        desks.append(
            f"""
<div class="desk-row">
  <div>
    <div class="desk-name">{esc(row["name"])}</div>
  </div>
  <div>
    <div class="desk-title">{esc(row["title"])}</div>
    <div class="mono desk-meta {tone}">{esc(row["meta"])}</div>
  </div>
  <div><button type="button" class="btn primary" data-go="{esc(row["href"].strip("/"))}">Open</button></div>
</div>
"""
        )
    roster = []
    for row in model["roster"]:
        roster.append(
            f"""
<div class="roster" data-roll="{esc(row["id"])}">
  <b>{esc(row["name"])}</b>
  <span class="role">{esc(row["role"])}</span>
  <span class="state {row["tone"]}">{esc(row["state"])}</span>
  <span class="age">{esc(row["age"])}</span>
</div>
"""
        )
    activity = []
    for row in model["activity"]:
        activity.append(
            f'<button type="button" class="act" data-go="{esc(row["href"].strip("/"))}"><time>{esc(row["time"])}</time><span class="who">{esc(row["who"])}</span><span class="msg">{esc(row["msg"])}</span></button>'
        )
    ask = f' <span class="attn">{esc(model["ask"])}</span>' if model.get("ask") else ""
    fx_cols = "".join(
        f'<div><span>{esc(col["name"])}</span><b class="mono">{esc(col["value"])}</b></div>'
        for col in model["fx_cols"]
    )
    core = core_mount(
        model["core_value"],
        model["core_label"],
        model["core_left"],
        model["core_right"],
        model["captions"],
        model["core_aria"],
    )
    return f"""
<div class="deck">
  <div class="rail">
    {panel("Freshness", chip(model["limits_chip"], model["limits_kind"]), "".join(limits_body), lead="left", label="Limits")}
    {panel("TX book", chip(model["book_chip"], model["book_kind"]), "".join(book_rows) + f'<p class="note">&gt; {esc(model["book_note"])}</p>', lead="left", label="Schedule")}
    {panel("Pulse", chip(model["pulse_chip"], model["pulse_kind"]), f'<div class="pulse-top"><div class="metric">{esc(model["pulse_value"])}<span>{esc(model["pulse_unit"])}</span></div>{sparkline(model["spark"])}</div>{"".join(meters)}<div class="mono pulse-foot">{esc(model["pulse_foot"])}</div>')}
  </div>
  <div class="center-col">
    <div class="greeting">
      <h1 id="greeting">Good evening, sir.</h1>
      <p class="brief">{esc(model["brief"])}{ask}</p>
    </div>
    <div class="core-wrap">
      {core}
    </div>
    <section class="panel desks">
      <header class="panel-h"><h2>Open a book</h2>{chip(model["desk_chip"], model["desk_kind"])}</header>
      {"".join(desks)}
      <div class="panel-f"><span>{esc(model["desk_more"])}</span><button type="button" class="btn text" data-go="futures">Open futures</button></div>
    </section>
  </div>
  <div class="rail">
    {panel("FX open", chip(model["fx_chip"], model["fx_kind"]), f'<div class="fx-amt">{esc(model["fx_value"])}</div><div class="delta {model["fx_delta_tone"]}">{esc(model["fx_delta"])} vs prior</div>{sparkline(model["fx_spark"], width=280, height=56)}<div class="trio">{fx_cols}</div>', lead="right", label="Spend")}
    {panel("Series", chip(model["roster_chip"], "signal"), "".join(roster), lead="right", label="Roster")}
    {panel("Activity", chip("Live", "signal", live=True), "".join(activity))}
  </div>
  {footer("OVERVIEW", model["foot_left"], model["foot_right"])}
</div>
"""


def page_header(kicker, title, status, value, label, left, right):
    mount = core_mount(value, label, left, right, [], f"{label} {value}. {left} {right}.", compact=True)
    return f"""
<div class="page-head">
  <div class="compact-core">{mount}</div>
  <div>
    <div class="page-kicker">{esc(kicker)}</div>
    <h1>{esc(title)}</h1>
    <div class="page-status">{esc(status)}</div>
  </div>
</div>
"""

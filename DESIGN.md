# JARVIS HUD — Dashboard Design System

A screen language for command dashboards. Inspired by the holographic HUDs in the *Iron Man* films (J.A.R.V.I.S. as a calm voice drawing light in air) and locked to the supplied command-deck snapshot: one cyan signal on near-black glass, a reactor core in the middle, and amber only when something needs a human.

This is an operational interface, not a poster. If a line does not carry data, a label, or a structural edge, it does not ship.

---

## 1. North star

> Thin light on a dark field. The center is an instrument. Color is rationed. The system sounds like a person who has already done the work.

Three tests for any new screen:

1. **Squint test.** With color removed, the layout still reads: core, three columns, labels, numbers.
2. **Ration test.** Cover the amber and red. The screen should look almost entirely one hue. If a second hue is decorative, delete it.
3. **Hour test.** Someone can stare at this for an hour. No bloom halos on body text, no looping glitch, no lens flare.

Film reference, translated for a flat display:

| In the films | On a dashboard |
|---|---|
| Light drawn in air, no material | 1px strokes. No drop shadows. No thick glass. |
| Arc reactor as the anchor | A radial core. Panels lead into it. |
| Cyan when nominal, gold when designing, red when locked on a threat | One signal palette. Amber = needs a human. Red = danger or a destructive action. |
| Telemetry, not marketing | Units, countdowns, names, states. Short sentences. |
| The suit is dark; the projection is the color | Surfaces stay near-black across palettes. Only the light changes. |

Public HUD studies that match this read (corner brackets, monospace telemetry, `#00d4ff`-family cyan, segmented rings) were used as confirmation, not as a second style. The snapshot wins when they disagree.

---

## 2. Principles

1. **One hue carries the light.** Everything nominal is the signal color. A second chromatic color always means a state.
2. **Lines and cut corners do the structure.** Hairline frames, 45° chamfers, leader lines. Not rounded cards, not shadows, not blur-as-decoration.
3. **The core is the room.** Side panels are instruments around a reactor, not a grid of equal widgets. Leader lines connect a panel to the core when that panel feeds it.
4. **Type is a readout.** Labels are tracked caps. Numbers are tabular. The only sentence on the overview is the briefing under the greeting.
5. **Motion is mechanical.** Linear rotation, short fades, a slow pulse. Nothing bounces, overshoots, or glitches.
6. **Amber is a voice raising itself.** It appears on pending counts, “needs you”, thresholds, and the one clause in the briefing that requires action. It is never a brand accent.
7. **Density with air.** Cockpit-dense, but every panel has an obvious title and one status chip. Do not fill empty space with fake circuit traces.

---

## 3. Voice

Jarvis is precise, dry, and slightly warm. He does not cheer.

- Greet once per session view: “Good morning, sir.” Time of day changes the adjective. “Sir” is allowed here and almost nowhere else.
- The briefing is two beats of fact, then the ask: “Six agents worked overnight. 41 tasks closed, **6 need your OK.**” Only the ask is amber.
- Status words are labels, not sentences: `WORKING`, `NEEDS YOU`, `ON TIME`, `UNDER BUDGET`, `LIVE`, `STANDBY`, `OFFLINE`.
- Activity lines are one clause, past tense, slightly human: “Payouts match invoices. Boring, as usual.” Truncate with an ellipsis, never wrap into a paragraph.
- Never: “Oops”, “Awesome”, “Let’s go”, “Uh oh”, exclamation marks, emoji, or “AI-powered”.
- Empty states still sound like the system: “Queue is clear. I’ll bring anything that needs you to the front.”
- Destructive confirmation is plain: “Deny the install? Patch will stop and wait.”

---

## 4. Color

Sampled from the reference snapshot, then named. Do not invent neighboring cyans.

### 4.1 Surfaces (constant across palettes)

The room does not change color. Palettes only recolor the light.

| Token | Hex | Use |
|---|---|---|
| `--bg` | `#05080C` | Page. Blue-black, not pure black, not navy. |
| `--bg-grid` | `#071116` | Faint engineering grid. |
| `--panel` | `#0A1219` | Panel fill. A 4% lift off the page. |
| `--panel-raised` | `#0E1A23` | Selected row, hover row, input well. |
| `--panel-inset` | `#071016` | Wells inside a panel (meter track, chart plot). |
| `--edge` | `#1D3A48` | 1px panel stroke. |
| `--edge-soft` | `rgba(61, 160, 184, 0.16)` | Dividers inside a panel. |
| `--edge-hot` | `rgba(60, 216, 240, 0.55)` | Hover / focus / active frame. Recolors with the signal. |

No elevation shadows. A panel is “in front” because it occludes the core and uses `--edge`, not because it floats.

### 4.2 Signal — Cyan (default palette)

| Token | Hex | Use |
|---|---|---|
| `--signal` | `#3CD8F0` | Strokes, working state, active nav, approve fill, chart line, meter ticks. |
| `--signal-hot` | `#A8F2FF` | Core bloom, focus ring, the brightest tick. Never body text. |
| `--signal-deep` | `#147A92` | Dimmer ring segments, secondary series. |
| `--signal-ink` | `#041016` | Text and icons on a solid signal fill. |
| `--signal-08` | `rgba(60, 216, 240, 0.08)` | Selected-row wash, chip fill. |
| `--signal-16` | `rgba(60, 216, 240, 0.16)` | Empty meter ticks, plot guides. |
| `--signal-35` | `rgba(60, 216, 240, 0.35)` | Leader lines, inactive ring segments. |

Contrast, checked against `--panel`: `--signal` is **11.0:1**, so it is legal for text as well as strokes. Still prefer `--text` for sentences. Signal-colored text is for status, numbers, and links.

### 4.3 Text

Text in the snapshot is never pure white. It is cooled toward the hologram.

| Token | Hex | Contrast on `--panel` | Use |
|---|---|---|---|
| `--text` | `#E7F6FA` | 17.0 | Greeting, primary numbers, row titles. |
| `--text-dim` | `#CCE8F0` | 14.7 | Clock, briefing body. |
| `--text-muted` | `#8FB4C0` | 8.5 | Meta: reset times, agent roles, “waited 18m”. |
| `--text-faint` | `#6A8A95` | 5.1 | Section labels, footer, axis captions. Minimum for 11px and up. Do not go dimmer. |

### 4.4 Attention and alarm (not part of the palette)

These stay put when the operator switches Cyan / Blue / Ice. They move only in Ember, where gold *is* the signal (see §4.5).

| Token | Hex | Meaning |
|---|---|---|
| `--attn` | `#FFB53A` | Needs a human. Pending counts, “NEEDS YOU”, threshold ticks, the ask in the briefing, “+48% vs avg” when the delta matters. |
| `--attn-deep` | `#C47A12` | Amber on an already-amber chip, or a tick past the threshold. |
| `--alarm` | `#FF4D5A` | Destructive, failing, or `HIGH` severity. Rare. |
| `--ok` | `#3CD8F0` | Nominal. Same as signal. Do not introduce a separate green. |

Green “success” is off-style. Nominal *is* the signal hue. A completed task does not turn green; it simply stops being amber.

### 4.5 Palettes

A palette swaps `--signal`, `--signal-hot`, `--signal-deep`, and the signal alphas. Surfaces, type, and (except Ember) attention stay.

| Palette | Signal | Hot | Deep | Notes |
|---|---|---|---|---|
| **Cyan** (default) | `#3CD8F0` | `#A8F2FF` | `#147A92` | The snapshot. Workshop hologram. |
| **Blue** | `#4C8DFF` | `#D6E6FF` | `#1E4FA8` | Deeper “helmet” blue. Same structure, cooler light. |
| **Ember** | `#FFB53A` | `#FFE3A3` | `#8A5A10` | Gold projection, as in the workshop design scenes. Attention can no longer be gold. |
| **Ice** | `#D7F6FF` | `#FFFFFF` | `#7FA8B8` | Desaturated, low glow. For long overnight watches. Borders use the signal at 22% opacity. |

**Ember exception.** When signal is gold:

- `--attn` becomes `#FF6A3D` (hot coral) so “needs you” still separates from working state.
- `--alarm` stays `#FF4D5A`.
- Approve buttons are gold with `--signal-ink` (`#1A1204`).
- Do not run Ember and amber-as-warning at the same time. That collapse is the failure mode of gold HUDs.

The switch itself is four chips in the top bar, labeled `CYAN` `BLUE` `EMBER` `ICE`. The active chip is a solid signal fill with ink text. Inactive chips are a 8px square of that palette’s signal plus a faint label. Persist the choice on the device.

### 4.6 Glow, used once

A hologram is thin light, not neon.

- **Allowed:** a tight text-shadow on the core numeral only, `0 0 18px rgba(60, 216, 240, 0.45)`. A 40px radial gradient behind the core at 25% signal.
- **Forbidden:** glow on body copy, glow on every border, stacked `box-shadow` halos, outer bloom that drops contrast of neighboring labels.

---

## 5. Typography

Two families. Not three.

| Role | Family | Why |
|---|---|---|
| Display and UI | [Rajdhani](https://fonts.google.com/specimen/Rajdhani) | Square, slightly condensed, already feels like a readout. Used for the greeting, panel titles, nav, buttons. |
| Telemetry | [Share Tech Mono](https://fonts.google.com/specimen/Share+Tech+Mono) | The monospace used by HUD studies of this style. Clock, percents, logs, meter values, activity timestamps. |

Fallbacks: `Rajdhani, "Segoe UI", sans-serif` and `"Share Tech Mono", "IBM Plex Mono", ui-monospace, monospace`.

Load weights 500 and 600 of Rajdhani, and 400 of Share Tech Mono. Do not use a lighter display weight; the hologram is drawn, not whispered. Do not use Orbitron, Audiowide, or a glitch display face. They read as costume.

### Scale

| Token | Size / line | Tracking | Weight | Case | Family |
|---|---|---|---|---|---|
| `--fs-greeting` | 32 / 36 | `-0.01em` | 600 | Sentence | Display |
| `--fs-core` | 44 / 44 | `-0.03em` | 600 | — | Display, tabular |
| `--fs-metric` | 28 / 30 | `-0.02em` | 600 | — | Display, tabular |
| `--fs-nav` | 13 / 16 | `0.08em` | 600 | Upper | Display |
| `--fs-title` | 12 / 16 | `0.14em` | 600 | Upper | Display |
| `--fs-body` | 14 / 20 | `0` | 500 | Sentence | Display |
| `--fs-row` | 13 / 18 | `0.01em` | 500 | Sentence | Display |
| `--fs-mono` | 12 / 16 | `0.02em` | 400 | As data | Mono |
| `--fs-label` | 10 / 14 | `0.16em` | 600 | Upper | Display |
| `--fs-clock` | 18 / 20 | `0.04em` | 400 | — | Mono, tabular |

Rules:

- Panel titles and section labels are uppercase. Row content and the briefing are not.
- All numbers that can change (clock, money, percents, counts, durations) use tabular lining figures. In CSS: `font-variant-numeric: tabular-nums`.
- Do not justify. Do not hyphenate. Truncate meta with an ellipsis.
- The greeting is the only large sentence. Do not put a second headline in a panel.

---

## 6. Geometry, space, grid

### Base

4px grid. Tokens: `4, 8, 12, 16, 20, 24, 32, 40`. Panel padding is **16px**. Gap between panels is **12px**. Page inset is **16px** (20px above 1440px wide).

### Corners

Panels are chamfered, not rounded.

```css
.panel {
  clip-path: polygon(
    10px 0, calc(100% - 10px) 0, 100% 10px,
    100% calc(100% - 10px), calc(100% - 10px) 100%,
    10px 100%, 0 calc(100% - 10px), 0 10px
  );
}
```

- Chamfer: **10px** on panels, **6px** on buttons and chips.
- Radius `999px` is forbidden, except the core rings and the live-status dot.
- If `clip-path` fights a shadow or a focus ring, drop the shadow. Keep the cut.

### Corner brackets

Optional, and only on hover, focus, or the panel that currently has the operator’s attention. Four 10×10px corners, 1px stroke, signal color, drawn in over 160ms. They sit **on** the chamfer, not outside it as a second frame. Do not put brackets on every panel at rest. That is costume.

### Strokes

1px. Never 2px on a resting panel. The active nav underline is 2px because it is a marker, not a border.

### Dashboard grid

Desktop, 1280 and up:

```text
┌ top bar, 56px ─────────────────────────────────────────────┐
│ rail 300px │  center, fluid, min 480px  │ rail 320px      │
│            │  greeting                    │                 │
│            │  core (absolute, centered)   │                 │
│            │  approvals (overlaps core)   │                 │
├ footer, 28px ──────────────────────────────────────────────┤
```

- Side rails are fixed. The center column gives its extra width to the core, up to a core diameter of **460px**.
- The core is centered on the middle column and may slide under the greeting and the approvals panel. Approvals paint **on top** of the lower ring. Leader lines terminate at panel edges; they never cross type.
- Below **1100px**, rails stack under a compact core (diameter 220px, no orbital essay). Approvals stay directly under the core.
- Below **720px**, one column. The top bar collapses to mark, active section, clock. Palette moves into a single swatch that opens the four choices. Approve / Deny remain side by side, each at least **44px** tall.

### Background field

- Base `--bg`.
- A square grid, **48px**, 1px, color `rgba(120, 180, 200, 0.045)`. It fades toward the edges with a radial mask so the corners go quiet.
- A vignette: radial gradient, transparent at 55% of the viewport, `rgba(0, 0, 0, 0.45)` at the edge. Pointer-events none.
- Scanlines are optional and must be almost invisible: repeating 1px line, `rgba(0, 0, 0, 0.18)`, 3px apart, opacity of the whole overlay **0.15**. Off when `prefers-reduced-transparency` or on battery-saver. Never animated.
- No particles, no starfield, no mouse-follow spotlight, no circuit-board illustration behind the panels.

---

## 7. Layout anatomy (the overview)

The overview is the reference composition. Other sections (Agents, Approvals, Tasks, Schedules, Usage) reuse the same top bar, panels, type, and core-as-header, but they do not each invent a new centerpiece.

### Top bar — 56px

Left to right:

1. **Mark.** `AGENT OS` in `--fs-nav`, `--text`. Under it, one muted line: “7 agents online”.
2. **Sections.** `OVERVIEW  AGENTS  APPROVALS  TASKS  SCHEDULES  USAGE`. Icon + label, 12px gap. Inactive: `--text-muted`. Active: `--text`, a signal icon, and a **2px** signal underline inset 8px from the label edges. Approvals carries a numeric badge in `--attn` (the digit only, no filled pill) when the count is non-zero.
3. **Palette.** Label `PALETTE` in `--fs-label`, then the four chips.
4. **Clock.** `14:06:08` in `--fs-clock`, `--text-dim`. Under it, `FRI 1 JAN 2027 PST` in `--fs-label`. Update the clock every second. Do not animate the digit change.

Hairline under the bar: `--edge`.

### Left rail

Three panels, stacked, equal gap.

**Usage limits.** Title + an `OK` chip (signal) or `WATCH` (amber) if any series is over 80%. Each series is one row: name in title case (`Claude`), window label (`5h window`) muted, percent in mono (amber if ≥ 60, text if below), “resets 2h 13m” faint. Under the row, a **segmented meter** (see §8).

**Today / schedule.** Title + `ON TIME` or `LATE` (alarm if a run was missed). A “next run” line in signal: “Competitor scan in 41m 40s”, tabular, ticking. Then rows of `time / name / owner`. The current row uses `--panel-raised` and a 2px signal bar on its left edge. A one-line footnote under the list, prefixed with `>`, muted: “Scout checks 12 pricing pages. Last week two of them moved.”

**Fleet pulse.** Title + a small amber-outline chip for the watch condition (`CONTEXT WATCH`), or a signal chip `NOMINAL`. One large metric (`17`) with unit `TASKS / H`. A sparkline to its right, 64px tall, signal stroke 1.5px, no fill, no dots except the last point. Under that, three segmented meters labeled in faint caps, value at the right. A footer line of three mono stats: `RETRIES 2 · AVG TASK 6M 40S · HANDOFFS 14`.

### Center

**Greeting block**, centered, sitting above the core but in normal flow so it never collides:

- “Good morning, sir.”
- Briefing, 14px, `--text-dim`, max-width 460px. The clause that needs the operator is `--attn`.

**Core.** Spec in §9. Orbital captions name the agents around the ring. Leader lines, labeled in `--fs-label` (`LIMITS`, `SCHEDULE`, `SPEND`, `ROSTER`), run from the midpoint of the matching panel edge to a 4px signal square on the outer ring. Lines are 1px `--signal-35`, with a single 45° bend. They are decorative-structural: hide them under 1100px.

**Waiting on you.** The action panel. Title left, chip `6 PENDING` in amber right. Rows in §8. Footer: “3 more in the queue” faint, left; `OPEN QUEUE` as a text button, signal, right.

### Right rail

**Spend today.** Title + `UNDER BUDGET` (signal) or `OVER BUDGET` (alarm). The amount in `--fs-metric`. The delta in amber if it is worth a look, muted if it is noise, with the words “vs avg”. A sparkline, then three columns: source name faint, amount in mono.

**Agent roster.** Title + `5 / 7 WORKING`. Rows: name (600), role muted, state, age muted. `WORKING` is signal. `NEEDS YOU` is amber. `OFFLINE` is faint, not red. `FAILED` is alarm.

**Activity.** Title + a `LIVE` chip with a 6px dot that pulses. Rows: timestamp in mono faint, agent name in signal, message in `--text` truncated to one line. Newest at the top. Do not auto-scroll the panel if the operator is hovering it.

### Footer — 28px

A corner mark (an L of two 12px signal strokes) then `OVERVIEW` and `UPTIME 41 D`, faint. Right side: `14 SESSIONS` and `LOCAL NODE`. This strip is wayfinding, not a second nav.

---

## 8. Components

### Panel

- Fill `--panel`, stroke 1px `--edge`, chamfer 10px, padding 16px.
- Header is a row: title left (`--fs-title`, `--text-faint`), status chip right. 12px below the header before content.
- Hover (pointer devices): stroke transitions to `--edge-hot` in 160ms. Brackets may draw in. The fill does not lighten.
- Do not nest panels. A well inside a panel uses `--panel-inset` and no second chamfer.

### Status chip

- Height 18px, padding 0 6px, chamfer 4px.
- 1px border at 70% of the status color, fill at 8% of that color, label in the status color, `--fs-label`.
- Contents are a word, not an icon-only mark. Color is never the only signal: the word is.
- Counts may sit inside the chip (`6 PENDING`) or as a bare amber digit in the nav. Do not use both a filled red bubble and a chip for the same count.

### Segmented meter

Not a continuous bar. A row of ticks.

- Tick: 2px wide, 8px tall, gap 2px. Radius 0.
- Filled ticks: `--signal`. Empty ticks: `--signal-16`.
- If the value crosses a threshold (default 80%), ticks past the threshold are `--attn`.
- Optional end cap: one amber tick standing 2px after the row, marking the limit. Use it on usage limits, not on every meter.
- The percent sits above the row, right-aligned, in mono. Do not also paint the percent inside the bar.
- Animate a value change by stepping ticks, 40ms stagger, not by stretching a width.

### Buttons

| Kind | Fill | Text | Border | When |
|---|---|---|---|---|
| Primary (Approve) | `--signal` | `--signal-ink` | none | The safe forward action. One per row. |
| Quiet (Deny) | `--panel-raised` | `--text-dim` | 1px `--edge` | The refusing action. Never red unless the action itself is destructive (`Abort`, `Revoke`). |
| Text | none | `--signal` | none | “Open queue”, footer actions. Underline on hover only. |
| Alarm | transparent | `--alarm` | 1px `--alarm` | Destructive confirm. Never the default. |

- Height 28px in dense rows, **36px** minimum on touch, **44px** under 720px. Padding 0 12px. Chamfer 6px. Label `--fs-label`.
- Hover: primary brightens toward `--signal-hot` (mix 20%). Quiet: border `--edge-hot`.
- Focus: 1px `--signal-hot` outline, offset 2px. Do not remove focus rings.
- Disabled: 40% opacity. Still show the label.

### Approval row

A single horizontal instrument, 56px, separated by `--edge-soft`.

```text
PATCH          Run npm install next@latest          [ DENY ] [ APPROVE ]
MEDIUM · COMMAND · waited 18m
```

- Agent name, `--fs-label`, `--text`, fixed 72px column.
- Title, `--fs-row`, `--text`, one line, ellipsis.
- Meta under the title: severity (`LOW` faint, `MEDIUM` amber, `HIGH` alarm), a kind word (`COMMAND`, `SEND`, `MERGE`), and age, all `--fs-mono`, separated by middots.
- Buttons right-aligned, Deny then Approve, 8px apart.
- Hovering the row uses `--panel-raised`. Do not reveal the buttons only on hover. They are the point of the panel.

### Roster row

40px. Name 72px. Role flex, muted. State 88px right-aligned. Age 32px, right, faint mono. No avatars, no presence dots besides the word. A face here is noise.

### Schedule row

32px. Time in mono, 48px column, muted; the active row’s time is signal. Name flex. Owner right, `--fs-label`, faint. Active row: `--panel-raised` plus a 2px signal inset on the left.

### Activity row

28px. Time 64px mono faint. Agent 64px signal, `--fs-label`. Message flex, `--fs-row`, ellipsis. The whole row can be a link. Do not add a second line.

### Sparkline

- Stroke 1.5px `--signal`, no area fill, no grid, no y-axis.
- End point: 3px filled circle, `--signal-hot`.
- Plot height 56–72px. Background `--panel-inset` is optional; the snapshot leaves the plot on the panel fill, and that is preferred.
- One series only. A second series is a second panel, not a second color.

### Tabs, inputs, dialogs

- **Tabs** are the top bar. Do not add a second tab row inside a panel. If a panel must filter, use text buttons in the header.
- **Text input.** Fill `--panel-inset`, 1px `--edge`, chamfer 6px, height 36px, mono 13px, caret `--signal`. Placeholder `--text-faint`. Focus: border `--signal`. No glow.
- **Dialog.** Same panel language, centered, max-width 440px, on a scrim `rgba(5, 8, 12, 0.72)`. No scale-up spring. Fade 120ms. Title is a panel title, not a greeting.
- **Toast.** Do not use toasts for “approved”. The row leaves. A failure can replace the row meta with one alarm sentence.

---

## 9. The core

The core is an instrument that reports fleet load. It is not a logo, not a button that “opens AI”, and not a place for a paragraph.

### Content

- Center numeral: `5 / 7` in `--fs-core`, `--text`, with the signal glow from §4.6.
- Above it, `--fs-label`: `FLEET LOAD` or, if the operator can drill in, `CLICK FOR ROLL CALL`.
- Below it, one status line, `--fs-label`: `WORKING  2 NEED YOU`. “WORKING” in signal, the count that needs the operator in amber.
- Around the outer ring, agent names in `--fs-label`, faint, set on the tangent (or horizontal if tangent type is too small to read — readability wins). The agent that currently needs a human is amber. One agent may carry a live caption outside the ring (`QUILL WORKING`) in signal; only one caption at a time.

### Geometry

Built as inline SVG, centered. Diameter **min(460px, 70% of the center column)**.

Rings, from the outside in:

1. **Tick ring.** 72 ticks, 1px, lengths alternating 6px and 3px, `--signal-35`.
2. **Segment ring.** 8 arcs, stroke 14px, rounded caps off, gaps of 8°. Colors alternate `--signal` and `--signal-deep`, one or two segments at 35% if that agent is idle. This ring rotates **80s linear, infinite**.
3. **Dashed ring.** r minus 28px, stroke 2px, dasharray `2 6`, `--signal`. Rotates **50s linear, reverse**.
4. **Inner ring.** stroke 1.5px, `--signal-hot` at 80% opacity. Static.
5. **Core disc.** Circle filled with `radial-gradient(circle, rgba(60,216,240,0.22), rgba(5,8,12,0) 70%)`.

The exact radii can flex. The stack cannot: ticks, thick segments, dashed counter-rotation, thin inner ring, disc, numeral.

### Behavior

- Hover or focus: rotation does not speed up. The inner ring opacity pulses once. The caption switches to `CLICK FOR ROLL CALL` if it was showing load.
- Click or Enter: a roll-call state. Segments light one at a time, 120ms each, in roster order, and the matching roster row on the right highlights. This is the only moment the core behaves like a control.
- Reduced motion: rotation stops. The segment ring still encodes who is working via brightness. The pulse stops.

Do not add crosshairs, targeting boxes, DNA helices, or a helmet wireframe to an operations dashboard. Those belong to a suit HUD, and they compete with the numbers. A suit schematic is allowed only on a dedicated diagnostics screen, and it follows the same stroke rules.

---

## 10. Motion

| What | Duration | Easing | Notes |
|---|---|---|---|
| Segment ring | 80s loop | linear | Continuous. |
| Dashed ring | 50s loop | linear | Reverse direction. |
| Core pulse | 2.4s | ease-in-out | Opacity of the inner glow, 0.45 → 0.9. Alternate, not both rings. |
| Live dot | 1.6s | ease-in-out | Opacity only. |
| Panel hover border | 160ms | linear | Color, not width. |
| Bracket draw | 160ms | linear | Stroke-dashoffset. |
| Row enter | 200ms | cubic-bezier(0.2, 0, 0, 1) | Opacity plus 6px translate. Stagger 40ms. No spring. |
| Tick meter update | 40ms × ticks | linear | Steps. |
| Dialog | 120ms | linear | Opacity of scrim and panel. |

- Nothing under 100ms except meter steps.
- Nothing over 400ms except the loops on the core.
- `prefers-reduced-motion: reduce` kills every loop and every translate. State changes are instant color changes.
- Do not animate the greeting. Do not type it out on every visit. A boot sequence is allowed **once** on first launch of a signed-in session, and it is a log of four lines in mono (“link up”, “roster”, “limits”, “ready”), 40ms per line, skippable on click. It does not play again on navigation.

---

## 11. States

| State | Surface | Word | Color |
|---|---|---|---|
| Nominal / working | unchanged | `WORKING`, `OK`, `ON TIME`, `UNDER BUDGET` | signal |
| Needs a human | unchanged | `NEEDS YOU`, `PENDING`, `WATCH` | amber |
| Late or over limit | unchanged | `LATE`, `OVER BUDGET` | alarm if the line was crossed, amber if it is only close |
| Failed | row wash `rgba(255, 77, 90, 0.06)` | `FAILED` | alarm |
| Offline / idle | unchanged | `OFFLINE`, `STANDBY` | faint text, dim ring segment |
| Selected | `--panel-raised` + 2px signal inset | — | signal |
| Loading | the meter or the row skeleton is 1px signal ticks at 16%, no shimmer sweep | `SYNCING` | faint |
| Empty | the panel stays; one mono sentence | see Voice | muted |

Loading is never a centered spinner and never a skeleton that mimics a different layout. Keep the frame; dim the values.

---

## 12. Do and do not

**Do**

- Keep every panel to one job: limits, schedule, pulse, spend, roster, activity, approvals.
- Put units on numbers (`$4.88`, `17 tasks/h`, `41m 40s`).
- Use the same agent names everywhere (roster, ring, activity, approvals).
- Let the core sit under the approvals panel. The overlap is the composition.
- Switch palettes by changing the signal tokens only.
- Write the dimmest text at `#6A8A95` or lighter. That is the floor.

**Do not**

- Do not use rounded SaaS cards, soft shadows, glass blur as the main material, or white backgrounds.
- Do not use purple-to-blue “AI” gradients, rainbow series, or a distinct color per agent.
- Do not use green for success.
- Do not fill the background with circuit traces, hexagon fields, or animated particles.
- Do not put a glow on labels.
- Do not use more than one alarm-colored element on screen unless several things are actually failing.
- Do not typeset in Orbitron, and do not set body copy in monospace. Mono is for data.
- Do not hide primary actions until hover.
- Do not autoplay a voice. If voice exists later, it is push-to-talk, and the visual is a single thin ring around the core, not a waveform wallpaper.
- Do not spell the style with novelty: no fake CRT curvature on the whole app, no chromatic aberration, no scanline strong enough to cut through glyphs.

---

## 13. Tokens

Paste into the root. Palette classes override only the signal block.

```css
:root,
[data-palette="cyan"] {
  --bg: #05080c;
  --bg-grid: #071116;
  --panel: #0a1219;
  --panel-raised: #0e1a23;
  --panel-inset: #071016;
  --edge: #1d3a48;
  --edge-soft: rgba(61, 160, 184, 0.16);

  --signal: #3cd8f0;
  --signal-hot: #a8f2ff;
  --signal-deep: #147a92;
  --signal-ink: #041016;
  --signal-08: rgba(60, 216, 240, 0.08);
  --signal-16: rgba(60, 216, 240, 0.16);
  --signal-35: rgba(60, 216, 240, 0.35);
  --edge-hot: rgba(60, 216, 240, 0.55);
  --core-glow: rgba(60, 216, 240, 0.45);

  --attn: #ffb53a;
  --attn-deep: #c47a12;
  --alarm: #ff4d5a;

  --text: #e7f6fa;
  --text-dim: #cce8f0;
  --text-muted: #8fb4c0;
  --text-faint: #6a8a95;

  --font-display: "Rajdhani", "Segoe UI", sans-serif;
  --font-mono: "Share Tech Mono", "IBM Plex Mono", ui-monospace, monospace;

  --chamfer: 10px;
  --chamfer-sm: 6px;
  --stroke: 1px;
  --pad: 16px;
  --gap: 12px;
  --bar-h: 56px;
  --footer-h: 28px;

  --ease-out: cubic-bezier(0.2, 0, 0, 1);
}

[data-palette="blue"] {
  --signal: #4c8dff;
  --signal-hot: #d6e6ff;
  --signal-deep: #1e4fa8;
  --signal-ink: #04101c;
  --signal-08: rgba(76, 141, 255, 0.08);
  --signal-16: rgba(76, 141, 255, 0.16);
  --signal-35: rgba(76, 141, 255, 0.35);
  --edge-hot: rgba(76, 141, 255, 0.55);
  --core-glow: rgba(76, 141, 255, 0.45);
}

[data-palette="ember"] {
  --signal: #ffb53a;
  --signal-hot: #ffe3a3;
  --signal-deep: #8a5a10;
  --signal-ink: #1a1204;
  --signal-08: rgba(255, 181, 58, 0.08);
  --signal-16: rgba(255, 181, 58, 0.16);
  --signal-35: rgba(255, 181, 58, 0.35);
  --edge-hot: rgba(255, 181, 58, 0.55);
  --core-glow: rgba(255, 181, 58, 0.4);
  --attn: #ff6a3d;
  --attn-deep: #c2410c;
}

[data-palette="ice"] {
  --signal: #d7f6ff;
  --signal-hot: #ffffff;
  --signal-deep: #7fa8b8;
  --signal-ink: #071016;
  --signal-08: rgba(215, 246, 255, 0.08);
  --signal-16: rgba(215, 246, 255, 0.14);
  --signal-35: rgba(215, 246, 255, 0.32);
  --edge-hot: rgba(215, 246, 255, 0.55);
  --core-glow: rgba(215, 246, 255, 0.35);
}
```

Chamfer utility:

```css
.panel {
  background: var(--panel);
  border: var(--stroke) solid var(--edge);
  clip-path: polygon(
    var(--chamfer) 0, calc(100% - var(--chamfer)) 0, 100% var(--chamfer),
    100% calc(100% - var(--chamfer)), calc(100% - var(--chamfer)) 100%,
    var(--chamfer) 100%, 0 calc(100% - var(--chamfer)), 0 var(--chamfer)
  );
  color: var(--text);
  font-family: var(--font-display);
}

.mono,
.clock,
.meter-value,
.activity time {
  font-family: var(--font-mono);
  font-variant-numeric: tabular-nums;
}
```

---

## 14. Accessibility

- Contrast floors are already met by the text tokens on `--panel` (5.1 at the dimmest). Do not introduce a fainter label color.
- Status is a word plus a color. Never a color alone, never a dot alone.
- Core roll-call is keyboard reachable: the core is a `button` with an accessible name (“Fleet load, 5 of 7 working, 2 need you. Activate for roll call.”).
- Approve and Deny are real buttons with the agent and the action in the name (“Approve Patch, run npm install”).
- Focus rings use `--signal-hot` and stay visible on the dark field.
- `prefers-reduced-motion` stops the rings, the live pulse, and row translates (§10).
- The clock and ticking countdowns expose a static `aria` value updated no more than once a minute for assistive tech, even though the visual ticks every second. Do not announce each second.
- Palette chips have text labels, not color squares alone.

---

## 15. Applying this to a new dashboard

1. Set the page to `--bg` and the grid. Mount the top bar and the footer before designing the middle.
2. Decide the one number the core (or the page header, if the page has no core) is for. Everything else is a panel that feeds it.
3. Use the panel, chip, meter, and row patterns before inventing a component.
4. Color only with `--signal`, `--attn`, and `--alarm`. If a design needs a fourth hue, the design is wrong.
5. Read the screen out loud in the voice from §3. If a label sounds like marketing, rewrite it as telemetry.

Section pages keep this system and drop what they do not need. A full-page Approvals queue does not grow a second reactor. It keeps the top bar, uses the approval row at a more generous 64px, and puts a **compact** core (120px) in the page header as a status instrument, not as a second layout.

---

## 16. References

- The supplied overview snapshot is the source of truth for composition: top bar with palette and clock, three columns, reactor core with leader lines, approvals overlapping the ring, amber reserved for human attention.
- *Iron Man* (2008) through *Avengers* workshop and helmet HUDs: emissive cyan linework, the arc reactor as a stack of rings, red only on threat lock, gold when the projection is a design tool.
- Shared conventions from public JARVIS-style HUD implementations: corner brackets, segmented arcs, monospace telemetry, a near-black field, signal cyan in the `#00d4ff`–`#3cd8f0` family (the snapshot’s measured signal is `#3CD8F0`).

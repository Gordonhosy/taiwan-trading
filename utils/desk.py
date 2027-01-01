from datetime import date

import pandas as pd
import streamlit as st

from utils.s3 import DataError, read_parquet, read_s3_text

TX = "臺股期貨"
INSTITUTIONS = (
    ("外資及陸資", "Foreign"),
    ("自營商", "Dealers"),
    ("投信", "Trusts"),
)
OI_COL = "多空未平倉口數淨額"


def _num(series):
    return pd.to_numeric(series, errors="coerce")


def fill_derived_values(df):
    def fill(dest, source, scale=1000):
        if source not in df.columns:
            return
        derived = _num(df[source]) * scale
        if dest not in df.columns:
            df[dest] = derived
        else:
            df[dest] = _num(df[dest]).fillna(derived)

    fill("trading_value_ntd", "多空交易契約金額淨額_千元")
    fill("open_interest_value_ntd", "多空未平倉契約金額淨額_千元")
    if not {"open_interest_value_ntd", "trading_value_ntd", "trading_value_usd"} <= set(df.columns):
        return df
    tv_ntd = _num(df["trading_value_ntd"])
    tv_usd = _num(df["trading_value_usd"])
    oi_ntd = _num(df["open_interest_value_ntd"])
    ok = tv_ntd.notna() & tv_usd.notna() & (tv_ntd != 0) & (tv_usd != 0) & oi_ntd.notna()
    derived_usd = (oi_ntd * tv_usd / tv_ntd).round(2).where(ok)
    if "open_interest_value_usd" not in df.columns:
        df["open_interest_value_usd"] = derived_usd
    else:
        df["open_interest_value_usd"] = _num(df["open_interest_value_usd"]).fillna(derived_usd)
    return df


@st.cache_data(ttl=300)
def load_futures():
    return fill_derived_values(read_parquet("taifex/institutional_futures/**/*.parquet", union_by_name=True))


@st.cache_data(ttl=300)
def load_fx():
    frame = read_parquet("usdtwd/daily/2024/01/*.parquet")
    frame["date"] = pd.to_datetime(frame["date"])
    return frame


def _age(day):
    if day is None:
        return None, "—", 0, True, True
    days = (date.today() - day).days
    if days <= 1:
        label = "today" if days <= 0 else "1d"
    else:
        label = f"{days}d"
    late = days > 6
    watch = days > 3
    score = max(0, 100 - days * 12)
    return days, label, score, watch, late


def _fmt_contracts(value):
    if value is None or value != value:
        return "—"
    return f"{value:,.0f}"


def _fmt_fx(value):
    if value is None or value != value:
        return "—"
    return f"{value:,.3f}"


def _day_label(day):
    if day is None:
        return "—"
    return f"{day.day} {day.strftime('%b').upper()}"


def build_overview():
    futures_error = None
    fx_error = None
    futures = None
    fx = None
    try:
        futures = load_futures()
    except DataError as e:
        futures_error = str(e)
    try:
        fx = load_fx()
    except DataError as e:
        fx_error = str(e)

    fut_refresh = read_s3_text("taifex/last_update.txt")
    fx_refresh = read_s3_text("usdtwd/last_update.txt")

    latest_day = None
    book_rows = []
    spark = []
    pulse_value = "—"
    meters = []
    if futures is not None and not futures.empty and "日期" in futures.columns:
        futures = futures.copy()
        futures["日期"] = pd.to_datetime(futures["日期"], errors="coerce")
        latest_day = futures["日期"].max()
        latest_date = None if pd.isna(latest_day) else latest_day.date()
        tx = futures[futures["商品名稱"] == TX] if "商品名稱" in futures.columns else futures.iloc[0:0]
        if not tx.empty and latest_day is not None:
            last = tx[tx["日期"] == latest_day]
            for code, name in INSTITUTIONS:
                row = last[last["身份別"] == code]
                value = _num(row[OI_COL]).iloc[0] if not row.empty and OI_COL in row.columns else None
                book_rows.append(
                    {
                        "time": _day_label(latest_date),
                        "name": name,
                        "owner": "NET",
                        "active": name == "Foreign",
                        "value": value,
                    }
                )
            foreign = tx[tx["身份別"] == INSTITUTIONS[0][0]].sort_values("日期")
            if OI_COL in foreign.columns:
                spark = [float(v) for v in _num(foreign[OI_COL]).dropna().tail(30).tolist()]
                if spark:
                    pulse_value = _fmt_contracts(spark[-1])
            abs_vals = [abs(r["value"]) for r in book_rows if r["value"] == r["value"] and r["value"] is not None]
            peak = max(abs_vals) if abs_vals else 1
            for row in book_rows:
                val = row["value"]
                score = 0 if val is None or val != val else min(100, abs(val) / peak * 100)
                meters.append({"name": row["name"].upper(), "value": _fmt_contracts(val), "score": score})
    else:
        latest_date = None

    fx_latest = None
    fx_prior = None
    fx_spark = []
    fx_hi = fx_lo = None
    if fx is not None and not fx.empty and "open" in fx.columns:
        fx = fx.sort_values("date")
        opens = _num(fx["open"]).dropna()
        if not opens.empty:
            fx_latest = float(opens.iloc[-1])
            fx_prior = float(opens.iloc[-2]) if len(opens) > 1 else None
            fx_spark = [float(v) for v in opens.tail(40).tolist()]
            window = opens.tail(30)
            fx_hi = float(window.max())
            fx_lo = float(window.min())
        fx_day = fx["date"].max().date()
    else:
        fx_day = None

    fut_days, fut_age, fut_score, fut_watch, fut_late = _age(latest_date if futures is not None else None)
    fx_days, fx_age, fx_score, fx_watch, fx_late = _age(fx_day)
    if futures_error:
        fut_late = True
        fut_score = 0
        fut_age = "FAIL"
    if fx_error:
        fx_late = True
        fx_score = 0
        fx_age = "FAIL"

    limits_late = fut_late or fx_late
    limits_watch = fut_watch or fx_watch
    if limits_late:
        limits_chip, limits_kind = "LATE", "alarm"
    elif limits_watch:
        limits_chip, limits_kind = "WATCH", "attn"
    else:
        limits_chip, limits_kind = "OK", "signal"

    delta = None if fx_latest is None or fx_prior is None else fx_latest - fx_prior
    delta_pct = 0 if not delta or not fx_prior else abs(delta) / abs(fx_prior) * 100
    if delta is None:
        fx_delta = "no prior print"
        fx_delta_tone = "mute"
    else:
        sign = "+" if delta > 0 else ""
        fx_delta = f"{sign}{delta:.3f}"
        fx_delta_tone = "warn" if delta_pct >= 0.3 else "mute"

    if fx_latest is not None:
        core_value = _fmt_fx(fx_latest)
        core_label = "USD/TWD OPEN"
    elif pulse_value != "—":
        core_value = pulse_value
        core_label = "TX NET"
    else:
        core_value = "—"
        core_label = "NO PRINT"

    late_n = int(bool(fut_late)) + int(bool(fx_late))
    core_left = "WORKING" if late_n == 0 else "CHECK"
    core_right = "" if late_n == 0 else f"{late_n} LATE"
    ask = None
    if late_n:
        ask = f"{late_n} series late." if late_n > 1 else "One series is late."
    elif futures_error or fx_error:
        ask = "A read failed."

    book_through = _day_label(latest_date) if latest_date else "unread"
    fx_bit = _fmt_fx(fx_latest) if fx_latest is not None else "unread"
    brief = f"Futures book through {book_through}. USD/TWD opened at {fx_bit}."

    captions = [
        {"name": "FOREIGN", "warn": False},
        {"name": "DEALERS", "warn": False},
        {"name": "TRUSTS", "warn": False},
        {"name": "USDTWD", "warn": fx_late or fx_watch},
    ]

    return {
        "futures_late": fut_late,
        "fx_late": fx_late,
        "limits": [
            {
                "name": "Futures",
                "window": "book",
                "value": fut_age,
                "sub": f"refreshed {fut_refresh}",
                "score": fut_score,
                "warn": fut_watch and not fut_late,
                "bad": fut_late,
            },
            {
                "name": "USD/TWD",
                "window": "open",
                "value": fx_age,
                "sub": f"refreshed {fx_refresh}",
                "score": fx_score,
                "warn": fx_watch and not fx_late,
                "bad": fx_late,
            },
        ],
        "limits_chip": limits_chip,
        "limits_kind": limits_kind,
        "book": book_rows or [{"time": "—", "name": "No TX print", "owner": "—", "active": False}],
        "book_chip": "LATE" if fut_late else "ON TIME",
        "book_kind": "alarm" if fut_late else "signal",
        "book_note": "TX is the Taiwan index future. Foreign net is the print read first.",
        "pulse_chip": "WATCH" if fut_watch else "NOMINAL",
        "pulse_kind": "attn" if fut_watch else "signal",
        "pulse_value": pulse_value,
        "pulse_unit": "NET CONTRACTS",
        "spark": spark,
        "meters": meters or [{"name": "FOREIGN", "value": "—", "score": 0}],
        "pulse_foot": f"SESSIONS {len(spark)} · LAST {book_through} · FX {fx_bit}",
        "brief": brief,
        "ask": ask,
        "core_value": core_value,
        "core_label": core_label,
        "core_left": core_left,
        "core_right": core_right,
        "core_aria": f"{core_label}, {core_value}. {core_left} {core_right}. Activate for roll call.",
        "captions": captions,
        "desks": [
            {
                "name": "FUTURES",
                "title": "Institutional net book",
                "meta": "FAILED · read" if futures_error else f"{'LATE' if fut_late else 'CURRENT'} · through {book_through}",
                "href": "/futures",
                "warn": fut_watch and not fut_late,
                "bad": bool(futures_error) or fut_late,
            },
            {
                "name": "USD/TWD",
                "title": "Daily open print",
                "meta": "FAILED · read" if fx_error else f"{'LATE' if fx_late else 'CURRENT'} · {fx_bit}",
                "href": "/usdtwd",
                "warn": fx_watch and not fx_late,
                "bad": bool(fx_error) or fx_late,
            },
        ],
        "desk_chip": "WATCH" if limits_watch or limits_late else "CLEAR",
        "desk_kind": "alarm" if limits_late else "attn" if limits_watch else "signal",
        "desk_more": "Both books stay on this node.",
        "fx_chip": "LATE" if fx_late else "UNDER BAND" if delta_pct < 0.3 else "MOVED",
        "fx_kind": "alarm" if fx_late else "attn" if delta_pct >= 0.3 else "signal",
        "fx_value": _fmt_fx(fx_latest),
        "fx_delta": fx_delta,
        "fx_delta_tone": fx_delta_tone,
        "fx_spark": fx_spark,
        "fx_cols": [
            {"name": "PRIOR", "value": _fmt_fx(fx_prior)},
            {"name": "HIGH 30", "value": _fmt_fx(fx_hi)},
            {"name": "LOW 30", "value": _fmt_fx(fx_lo)},
        ],
        "roster": [
            {
                "id": "futures",
                "name": "FUTURES",
                "role": "institutional book",
                "state": "FAILED" if futures_error else "LATE" if fut_late else "WORKING",
                "tone": "bad" if futures_error or fut_late else "ok",
                "age": fut_age,
            },
            {
                "id": "fx",
                "name": "USD/TWD",
                "role": "daily open",
                "state": "FAILED" if fx_error else "LATE" if fx_late else "WORKING",
                "tone": "bad" if fx_error or fx_late else "ok",
                "age": fx_age,
            },
        ],
        "roster_chip": f"{2 - late_n} / 2 WORKING",
        "activity": [
            {
                "time": book_through[:6],
                "who": "FUTURES",
                "msg": "Book closed. Foreign net is the first print." if not futures_error else "Book did not load.",
                "href": "/futures",
            },
            {
                "time": _day_label(fx_day)[:6] if fx_day else "—",
                "who": "FX",
                "msg": f"Open printed {_fmt_fx(fx_latest)}." if fx_latest is not None else "Open did not load.",
                "href": "/usdtwd",
            },
            {
                "time": "REF",
                "who": "NODE",
                "msg": f"Futures refresh {fut_refresh}.",
                "href": "/futures",
            },
        ],
        "foot_left": f"BOOK {book_through}",
        "foot_right": "2 SERIES",
    }

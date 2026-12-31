import sys
import tempfile
from datetime import datetime, timedelta
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from download_historical_institutional import fetch_day, get_trading_days


def extract_taifex():
    end = datetime.now()
    start = end - timedelta(days=14)
    days = get_trading_days(start.strftime("%Y-%m-%d"), end.strftime("%Y-%m-%d"))
    with tempfile.TemporaryDirectory() as raw:
        for d in reversed(days):
            df = fetch_day(d, raw)
            if df is None or df.empty:
                continue
            required = {"商品名稱", "身份別", "日期", "多空交易口數淨額"}
            missing = required - set(df.columns)
            if missing:
                raise SystemExit(f"ERROR: missing columns {sorted(missing)}")
            if len(df) < 20:
                raise SystemExit(f"ERROR: {d} only has {len(df)} rows")
            print(f"OK taifex {d}: {len(df)} rows, {df['商品名稱'].nunique()} contracts")
            return
    raise SystemExit("ERROR: TAIFEX extract returned no rows")


def extract_usdtwd():
    import pandas as pd
    import yfinance as yf

    raw = yf.download("USDTWD=X", period="10d", progress=False, auto_adjust=False)
    if raw is None or getattr(raw, "empty", True):
        raise SystemExit("ERROR: yfinance returned no rows")
    if isinstance(raw.columns, pd.MultiIndex):
        raw.columns = raw.columns.get_level_values(0)
    if "Open" not in raw.columns:
        raise SystemExit(f"ERROR: Open column missing ({list(raw.columns)})")
    opens = pd.to_numeric(raw["Open"], errors="coerce").dropna()
    if opens.empty:
        raise SystemExit("ERROR: yfinance Open prices were empty")
    print(f"OK usdtwd: {len(opens)} open prices, latest {opens.iloc[-1]}")


if __name__ == "__main__":
    extract_taifex()
    extract_usdtwd()
    print("extraction ok")

import io
import os
from datetime import date, datetime

import boto3
import pandas as pd
import yfinance as yf
from zoneinfo import ZoneInfo

HISTORY_START = date(2024, 1, 1)
MIN_ROWS = 100

bucket = os.environ["TAIFEX_S3_BUCKET"]
region = os.environ.get("TAIFEX_S3_REGION", "ap-southeast-2")
s3 = boto3.client("s3", region_name=region)
key = "usdtwd/daily/2024/01/usdtwd.parquet"
local_path = "data/usdtwd/daily/2024/01/usdtwd.parquet"


def abort(msg):
    print(msg)
    raise SystemExit(1)


def download_opens(start):
    raw = yf.download("USDTWD=X", start=start.isoformat(), progress=False, auto_adjust=False)
    if raw is None or getattr(raw, "empty", True):
        abort("ERROR: yfinance returned no rows. Aborting.")
    if isinstance(raw.columns, pd.MultiIndex):
        raw.columns = raw.columns.get_level_values(0)
    if "Open" not in raw.columns:
        abort(f"ERROR: Open column missing ({list(raw.columns)}). Aborting.")
    df = raw[["Open"]].reset_index()
    df.columns = ["date", "open"]
    df["date"] = pd.to_datetime(df["date"]).dt.date
    df["open"] = pd.to_numeric(df["open"], errors="coerce")
    df = df.dropna(subset=["date", "open"]).drop_duplicates("date").sort_values("date")
    if df.empty:
        abort("ERROR: yfinance rows had no usable Open prices. Aborting.")
    return df.reset_index(drop=True)


def read_existing():
    try:
        obj = s3.get_object(Bucket=bucket, Key=key)
        payload = obj["Body"].read()
    except Exception as e:
        abort(f"WARNING: Could not read existing S3 data ({e}). Aborting to protect history.")
    if not payload:
        abort("ERROR: existing S3 object is empty. Aborting to protect history.")
    try:
        df = pd.read_parquet(io.BytesIO(payload))
    except Exception as e:
        abort(f"WARNING: Could not parse existing S3 data ({e}). Aborting to protect history.")
    if "date" not in df.columns or "open" not in df.columns:
        abort(f"ERROR: existing file columns {list(df.columns)}. Aborting.")
    df = df.copy()
    df["date"] = pd.to_datetime(df["date"]).dt.date
    df["open"] = pd.to_numeric(df["open"], errors="coerce")
    df = df.dropna(subset=["date", "open"]).drop_duplicates("date").sort_values("date")
    return df.reset_index(drop=True)


def main():
    df_old = read_existing()
    df_new = download_opens(HISTORY_START)
    if len(df_new) < MIN_ROWS:
        abort(f"ERROR: fresh download only has {len(df_new)} rows. Refusing to overwrite S3.")
    if df_new["date"].min() > HISTORY_START:
        abort(f"ERROR: fresh download starts {df_new['date'].min()}, expected {HISTORY_START}. Aborting.")

    df = pd.concat([df_old, df_new], ignore_index=True)
    df = df.drop_duplicates("date", keep="last").sort_values("date").reset_index(drop=True)

    if len(df) < MIN_ROWS:
        abort(f"ERROR: final dataset only has {len(df)} rows. Refusing to overwrite S3.")
    if len(df) < len(df_old):
        abort(f"ERROR: final dataset shrank from {len(df_old)} to {len(df)} rows. Aborting.")
    if df["date"].min() > HISTORY_START:
        abort(f"ERROR: final dataset starts {df['date'].min()}, expected {HISTORY_START}. Aborting.")
    if df["date"].max() < df_old["date"].max():
        abort(f"ERROR: final max date {df['date'].max()} is before existing {df_old['date'].max()}. Aborting.")

    os.makedirs(os.path.dirname(local_path), exist_ok=True)
    buf = io.BytesIO()
    df.to_parquet(buf, index=False)
    payload = buf.getvalue()
    check = pd.read_parquet(io.BytesIO(payload))
    if len(check) < MIN_ROWS or len(check) < len(df_old):
        abort(f"ERROR: parquet check failed ({len(check)} rows). Aborting.")

    with open(local_path, "wb") as f:
        f.write(payload)
    s3.put_object(Bucket=bucket, Key=key, Body=payload)

    last = datetime.now(ZoneInfo("Asia/Taipei")).strftime("%Y-%m-%d %H:%M")
    marker_path = "data/usdtwd/last_update.txt"
    os.makedirs(os.path.dirname(marker_path), exist_ok=True)
    with open(marker_path, "w") as f:
        f.write(last)
    s3.put_object(Bucket=bucket, Key="usdtwd/last_update.txt", Body=last.encode())
    print(f"Updated {len(df)} rows {df['date'].min()} -> {df['date'].max()} (was {len(df_old)} rows through {df_old['date'].max()})")


if __name__ == "__main__":
    main()

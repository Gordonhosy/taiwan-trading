import os
import time
import random
import argparse
from datetime import datetime, timedelta
from zoneinfo import ZoneInfo
import requests
import pandas as pd
import boto3
from io import BytesIO, StringIO

def get_trading_days(start, end):
    rng = pd.bdate_range(start, end)
    return [d.strftime("%Y/%m/%d") for d in rng]

def fetch_day(d, raw_dir, max_retries=3):
    os.makedirs(raw_dir, exist_ok=True)
    url = f"https://www.taifex.com.tw/cht/3/futContractsDate?queryDate={d}"
    
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36",
        "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,image/apng,*/*;q=0.8",
        "Accept-Language": "zh-TW,zh;q=0.9,en-US;q=0.8,en;q=0.7",
        "Referer": "https://www.taifex.com.tw/cht/3/futContractsDate",
        "Connection": "keep-alive",
    }

    for attempt in range(max_retries):
        try:
            resp = requests.get(url, timeout=30, headers=headers)
            text = resp.text
            raw_path = f"{raw_dir}/futContractsDate_{d.replace('/', '')}.html"
            with open(raw_path, "w", encoding="utf-8") as f:
                f.write(text)

            # Validate that the page actually contains data for the requested date
            # (the site often returns latest data for old/missing dates)
            date_str1 = d.replace('/', '')          # 20261111
            if date_str1 not in text and d not in text:
                print(f'  {d}: page does not contain the requested date (probably no data or fallback)')
                return pd.DataFrame()

            tables = pd.read_html(StringIO(text), flavor="lxml")
            if not tables:
                return pd.DataFrame()

            df = tables[0]
            for t in tables:
                if len(t) > len(df):
                    df = t
            if len(df.columns) < 15:
                return pd.DataFrame()

            df = df.iloc[:, :15].copy()
            df.columns = [
                "序號", "商品名稱", "身份別",
                "多方交易口數", "多方交易契約金額_千元",
                "空方交易口數", "空方交易契約金額_千元",
                "多空交易口數淨額", "多空交易契約金額淨額_千元",
                "多方未平倉口數", "多方未平倉契約金額_千元",
                "空方未平倉口數", "空方未平倉契約金額_千元",
                "多空未平倉口數淨額", "多空未平倉契約金額淨額_千元",
            ]
            df = df.drop(columns=["序號"], errors="ignore")
            df["身份別"] = df["身份別"].replace({"外資": "外資及陸資"})
            df = df[df["商品名稱"].notna() & (df["商品名稱"].astype(str).str.strip() != "")]
            if df.empty:
                return df

            df["日期"] = int(d.replace("/", ""))
            num_cols = [c for c in df.columns if c not in ["序號", "商品名稱", "身份別", "日期"]]
            for c in num_cols:
                df[c] = pd.to_numeric(df[c].astype(str).str.replace(",", "").str.strip(), errors="coerce")

            print(f"  {d}: parsed {len(df)} rows")
            return df

        except Exception as e:
            if attempt == max_retries - 1:
                print(f"  {d} parse error after retries: {e}")
                return pd.DataFrame()
            time.sleep(2 ** attempt + random.uniform(0.5, 1.5))
    return pd.DataFrame()

MIN_DAY_ROWS = 20

def load_usdtwd():
    path = "data/usdtwd/daily/2024/01/usdtwd.parquet"
    fx = None
    if os.path.exists(path):
        fx = pd.read_parquet(path)
    if fx is None or len(fx) < 100 or "open" not in fx.columns:
        bucket = os.environ.get("TAIFEX_S3_BUCKET")
        if not bucket:
            raise RuntimeError("USDTWD unavailable locally and TAIFEX_S3_BUCKET is not set")
        s3 = boto3.client("s3", region_name=os.environ.get("TAIFEX_S3_REGION", "ap-southeast-2"))
        obj = s3.get_object(Bucket=bucket, Key="usdtwd/daily/2024/01/usdtwd.parquet")
        fx = pd.read_parquet(BytesIO(obj["Body"].read()))
    if len(fx) < 100 or "open" not in fx.columns:
        raise RuntimeError(f"USDTWD unusable ({len(fx)} rows, cols={list(fx.columns)})")
    fx = fx.copy()
    fx["date"] = pd.to_datetime(fx["date"]).dt.strftime("%Y%m%d")
    fx["open"] = pd.to_numeric(fx["open"], errors="coerce")
    fx = fx.dropna(subset=["date", "open"]).drop_duplicates("date")
    return fx

def store_to_parquet(df, base_path="data/parquet"):
    """Write daily Parquet files using Hive partitioning (date=YYYYMMDD).
    This is ideal for S3 + DuckDB.
    """
    if df.empty:
        return 0

    # Normalize column names
    df.columns = [
        str(c).lower().strip().replace(" ", "_").replace("(", "").replace(")", "").replace("/", "_")
        for c in df.columns
    ]

    if "日期" not in df.columns:
        return 0

    df = df.copy()
    df["日期"] = df["日期"].astype(str).str.zfill(8)

    # New fields: Trading Value NTD + USD (requires USDTWD)
    if "多空交易契約金額淨額_千元" in df.columns:
        df["trading_value_ntd"] = df["多空交易契約金額淨額_千元"] * 1000
    if "多空未平倉契約金額淨額_千元" in df.columns:
        df["open_interest_value_ntd"] = df["多空未平倉契約金額淨額_千元"] * 1000

    usdtwd = load_usdtwd()
    before = len(df)
    df = df.merge(usdtwd[["date", "open"]], left_on="日期", right_on="date", how="left")
    if len(df) != before:
        raise RuntimeError(f"USDTWD merge changed row count from {before} to {len(df)}")
    if "trading_value_ntd" in df.columns:
        df["trading_value_usd"] = (df["trading_value_ntd"] / df["open"]).round(2).astype("float64")
    if "open_interest_value_ntd" in df.columns:
        df["open_interest_value_usd"] = (df["open_interest_value_ntd"] / df["open"]).round(2).astype("float64")
    missing_fx = sorted(df.loc[df["open"].isna(), "日期"].unique())
    df = df.drop(columns=["date", "open"], errors="ignore")
    if missing_fx:
        raise RuntimeError(f"USDTWD missing for {missing_fx}. Refusing to write null USD columns.")

    total_written = 0
    for date_val in sorted(df["日期"].unique()):
        day_df = df[df["日期"] == date_val].copy()
        if len(day_df) < MIN_DAY_ROWS:
            raise RuntimeError(f"{date_val} only has {len(day_df)} rows. Refusing to write.")
        if "open_interest_value_usd" not in day_df.columns or day_df["open_interest_value_usd"].isna().any():
            raise RuntimeError(f"{date_val} missing open_interest_value_usd. Refusing to write.")
        partition_dir = os.path.join(base_path, "institutional_futures", f"date={date_val}")
        os.makedirs(partition_dir, exist_ok=True)
        out_path = os.path.join(partition_dir, f"{date_val}.parquet")
        day_df.to_parquet(out_path, index=False, compression="snappy")
        print(f"  Wrote {len(day_df)} rows to {out_path}")
        total_written += len(day_df)

    return total_written

def main():
    p = argparse.ArgumentParser()
    p.add_argument("--days", type=int, default=5)
    p.add_argument("--start", default=None)
    p.add_argument("--end", default=None)
    args = p.parse_args()
    if args.start and args.end:
        days = get_trading_days(args.start, args.end)
    else:
        end = datetime.now()
        start = end - timedelta(days=args.days + 20)
        days = get_trading_days(start.strftime("%Y-%m-%d"), end.strftime("%Y-%m-%d"))[-args.days:]
    print(f"Fetching {len(days)} trading days")
    total = 0
    ok = 0
    for d in days:
        try:
            df = fetch_day(d, "data/raw")
            written = store_to_parquet(df)
            total += written
            if not df.empty:
                ok += 1
            print(f"{d}: {written} rows written to Parquet")
        except Exception as e:
            print(f"{d} error: {e}")
        time.sleep(random.uniform(4.0, 7.0))  # More polite delay with jitter
    print(f"Done: {ok}/{len(days)} days with data, {total} total rows written to Parquet.")

    # Record the actual fetch time (in Taiwan time) so the dashboard can show
    # the real refresh time instead of filesystem mtime (which is pull time).
    try:
        now_tw = datetime.now(ZoneInfo("Asia/Taipei")).strftime("%Y-%m-%d %H:%M")
        os.makedirs("data", exist_ok=True)
        with open("data/last_update.txt", "w", encoding="utf-8") as f:
            f.write(now_tw)
        print(f"Recorded last_update: {now_tw} (Asia/Taipei)")
    except Exception as e:
        print(f"Warning: could not write last_update.txt: {e}")

if __name__ == "__main__":
    main()

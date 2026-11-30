import os
import pandas as pd
from glob import glob

def add_trading_value_columns(base_path="data/parquet/institutional_futures"):
    # Load USDTWD (now has 'open' column) - require full history
    try:
        usdtwd = pd.read_parquet("data/usdtwd/daily/2024/01/usdtwd.parquet")
        if len(usdtwd) < 100:
            print(f"ERROR: USDTWD only has {len(usdtwd)} rows - refusing to proceed")
            return
        usdtwd["date"] = pd.to_datetime(usdtwd["date"]).dt.strftime("%Y%m%d")
        usdtwd = usdtwd[["date", "open"]].rename(columns={"open": "usdtwd"})
    except Exception as e:
        print("Could not load USDTWD data:", e)
        return

    pattern = os.path.join(base_path, "date=*", "*.parquet")
    files = sorted(glob(pattern))
    if len(files) < 50:
        print(f"ERROR: only {len(files)} daily files found - refusing to modify (run full sync first)")
        return

    print(f"Processing {len(files)} daily files...")

    for f in files:
        try:
            df = pd.read_parquet(f)
            updated = False

            # Trading volume
            if "多空交易契約金額淨額_千元" in df.columns:
                df["trading_value_ntd"] = df["多空交易契約金額淨額_千元"] * 1000
                updated = True

            # Open Interest
            if "多空未平倉契約金額淨額_千元" in df.columns:
                df["open_interest_value_ntd"] = df["多空未平倉契約金額淨額_千元"] * 1000
                updated = True

            if updated:
                # Merge USDTWD (now using correct 'open' column)
                df = df.merge(usdtwd, left_on="日期", right_on="date", how="left")

                if "trading_value_ntd" in df.columns:
                    df["trading_value_usd"] = (df["trading_value_ntd"] / df["usdtwd"]).round(2)
                if "open_interest_value_ntd" in df.columns:
                    df["open_interest_value_usd"] = (df["open_interest_value_ntd"] / df["usdtwd"]).round(2)

                df = df.drop(columns=["date", "usdtwd"], errors="ignore")
                df.to_parquet(f, index=False, compression="snappy")
                print(f"Updated: {f}")
            else:
                print(f"Skipped (no target columns): {f}")
        except Exception as e:
            print(f"Error on {f}: {e}")

    print("Done.")

if __name__ == "__main__":
    add_trading_value_columns()

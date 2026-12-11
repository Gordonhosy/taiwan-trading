import os
import pandas as pd
import boto3
from glob import glob

def repair_futures_columns():
    bucket = os.environ.get("TAIFEX_S3_BUCKET")
    region = os.environ.get("TAIFEX_S3_REGION", "ap-southeast-2")
    if not bucket:
        print("TAIFEX_S3_BUCKET not set")
        return

    s3 = boto3.client("s3", region_name=region)
    prefix = "taifex/institutional_futures/"

    # Load USDTWD (must have 'open' column)
    try:
        usdtwd = pd.read_parquet("data/usdtwd/daily/2024/01/usdtwd.parquet")
        if len(usdtwd) < 100:
            print("ERROR: USDTWD data too small")
            return
        usdtwd["date"] = pd.to_datetime(usdtwd["date"]).dt.strftime("%Y%m%d")
        usdtwd = usdtwd[["date", "open"]].rename(columns={"open": "usdtwd"})
    except Exception as e:
        print("Could not load USDTWD:", e)
        return

    # List all daily files in S3
    paginator = s3.get_paginator("list_objects_v2")
    pages = paginator.paginate(Bucket=bucket, Prefix=prefix)

    files_to_fix = []
    for page in pages:
        for obj in page.get("Contents", []):
            if obj["Key"].endswith(".parquet"):
                files_to_fix.append(obj["Key"])

    print(f"Found {len(files_to_fix)} files in S3")

    for key in files_to_fix:
        local_path = f"tmp_repair/{key.split('/')[-1]}"
        os.makedirs(os.path.dirname(local_path), exist_ok=True)

        date_part = key.split("date=")[-1].split("/")[0]
        if date_part < "20261123":
            continue
        try:
            s3.download_file(bucket, key, local_path)
            df = pd.read_parquet(local_path)

            original_len = len(df)
            needs_oi = "open_interest_value_ntd" not in df.columns or df["open_interest_value_ntd"].isna().all()
            needs_usd = "open_interest_value_usd" not in df.columns or df["open_interest_value_usd"].isna().all()
            updated = False
            if "多空交易契約金額淨額_千元" in df.columns and "trading_value_ntd" not in df.columns:
                df["trading_value_ntd"] = df["多空交易契約金額淨額_千元"] * 1000
                updated = True

            if "多空未平倉契約金額淨額_千元" in df.columns and needs_oi:
                df["open_interest_value_ntd"] = df["多空未平倉契約金額淨額_千元"] * 1000
                updated = True

            if updated or needs_usd:
                if len(df) < 20:
                    print(f"ERROR: {key} only has {len(df)} rows. Refusing to write.")
                    continue
                fx = usdtwd.drop_duplicates("date")
                df = df.merge(fx, left_on="日期", right_on="date", how="left")
                if len(df) != original_len:
                    print(f"ERROR: {key} row count changed {original_len} -> {len(df)}. Refusing to write.")
                    continue
                if "trading_value_ntd" in df.columns:
                    df["trading_value_usd"] = (df["trading_value_ntd"] / df["usdtwd"]).round(2).astype("float64")
                if "open_interest_value_ntd" in df.columns:
                    df["open_interest_value_usd"] = (df["open_interest_value_ntd"] / df["usdtwd"]).round(2).astype("float64")
                if df["open_interest_value_usd"].isna().any() or df["trading_value_usd"].isna().any():
                    print(f"ERROR: {key} still has null USD. Refusing to write.")
                    continue
                df = df.drop(columns=["date", "usdtwd"], errors="ignore")
                if len(df) != original_len:
                    print(f"ERROR: {key} row count changed after cleanup. Refusing to write.")
                    continue

                df.to_parquet(local_path, index=False, compression="snappy")
                check = pd.read_parquet(local_path)
                if len(check) < 20 or len(check) != original_len or check["open_interest_value_usd"].isna().any():
                    print(f"ERROR: {key} parquet check failed. Refusing to upload.")
                    continue
                s3.upload_file(local_path, bucket, key)
                print(f"Repaired: {key} ({len(check)} rows)")
            else:
                print(f"Already good: {key}")

        except Exception as e:
            print(f"Error on {key}: {e}")

    print("Repair finished.")

if __name__ == "__main__":
    repair_futures_columns()

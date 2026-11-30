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

        try:
            s3.download_file(bucket, key, local_path)
            df = pd.read_parquet(local_path)

            updated = False
            if "多空交易契約金額淨額_千元" in df.columns and "trading_value_ntd" not in df.columns:
                df["trading_value_ntd"] = df["多空交易契約金額淨額_千元"] * 1000
                updated = True

            if "多空未平倉契約金額淨額_千元" in df.columns and "open_interest_value_ntd" not in df.columns:
                df["open_interest_value_ntd"] = df["多空未平倉契約金額淨額_千元"] * 1000
                updated = True

            if updated:
                df = df.merge(usdtwd, left_on="日期", right_on="date", how="left")
                if "trading_value_ntd" in df.columns:
                    df["trading_value_usd"] = (df["trading_value_ntd"] / df["usdtwd"]).round(2)
                if "open_interest_value_ntd" in df.columns:
                    df["open_interest_value_usd"] = (df["open_interest_value_ntd"] / df["usdtwd"]).round(2)
                df = df.drop(columns=["date", "usdtwd"], errors="ignore")

                df.to_parquet(local_path, index=False, compression="snappy")
                s3.upload_file(local_path, bucket, key)
                print(f"Repaired: {key}")
            else:
                print(f"Already good: {key}")

        except Exception as e:
            print(f"Error on {key}: {e}")

    print("Repair finished.")

if __name__ == "__main__":
    repair_futures_columns()

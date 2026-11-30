import pandas as pd
import os
import boto3

bucket = os.environ.get("TAIFEX_S3_BUCKET")
region = os.environ.get("TAIFEX_S3_REGION", "ap-southeast-2")
key = "usdtwd/daily/2024/01/usdtwd.parquet"
path = "data/usdtwd/daily/2024/01/usdtwd.parquet"

os.makedirs(os.path.dirname(path), exist_ok=True)

# Always pull from S3 first if possible (never risk overwriting good data)
if bucket:
    s3 = boto3.client("s3", region_name=region)
    try:
        s3.download_file(bucket, key, path)
        print("Downloaded full USDTWD from S3")
    except Exception as e:
        print(f"Could not download from S3: {e}")

if os.path.exists(path):
    df = pd.read_parquet(path)
    if len(df) < 10:
        print(f"ERROR: only {len(df)} rows - refusing to modify")
    elif "close" in df.columns:
        df = df.rename(columns={"close": "open"})
        df.to_parquet(path, index=False)
        print("Renamed USDTWD column close -> open")
        if bucket:
            s3.upload_file(path, bucket, key)
            print("Uploaded fixed file back to S3")
    else:
        print("USDTWD already has 'open'")
else:
    print("No USDTWD file available")
